"""
Multilingual Neural TTS Audio Engine for TamilBridge.
Primary: Google Gemini TTS (gemini-3.8-flash-tts, secondary gemini-3.8-flash-lite-tts)
  -> Natively speaks mixed-script target language + Tamil in one studio voice.
Fallback: Free edge-tts with inline Tamil Unicode voice switching (ta-IN-PallaviNeural)
  -> Guarantees zero skipped Tamil words even if Gemini TTS quota is reached.
"""

import asyncio
import base64
import os
import re
import subprocess
import edge_tts
import requests


GEMINI_TTS_MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

VOICE_MAP = {
    "en": "en-US-AvaNeural",
    "ms": "ms-MY-YasminNeural",
    "fr": "fr-FR-DeniseNeural",
    "de": "de-DE-KatjaNeural",
    "ja": "ja-JP-NanamiNeural",
    "ko": "ko-KR-SunHiNeural",
    "si": "si-LK-ThiliniNeural",
    "ta": "ta-IN-PallaviNeural",
}

TAMIL_RUN_RE = re.compile(r"([\u0B80-\u0BFF]+(?:\s+[\u0B80-\u0BFF]+)*)")
HAS_SPEECH_RE = re.compile(r"[\w\u0B80-\u0BFF\u0D80-\u0DFF\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]")


async def _synth_async(text: str, voice: str, out_path: str, rate: str = "+0%") -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(out_path)


def synthesize_edge_tts(text: str, lang_code: str, out_path: str, rate: str = "+0%") -> str:
    """Generate MP3 speech file using edge-tts."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    voice = VOICE_MAP.get(lang_code, VOICE_MAP["en"])
    asyncio.run(_synth_async(text, voice, out_path, rate=rate))
    return out_path


def get_audio_duration(path: str) -> float:
    """Return duration of audio file in seconds via ffprobe."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        path,
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def _split_script_segments(text: str, lang_code: str) -> list[tuple[str, str]]:
    """Split mixed script text into [(lang_code, chunk), ...] keeping Tamil inline."""
    parts = TAMIL_RUN_RE.split(text)
    segments: list[tuple[str, str]] = []
    for part in parts:
        cleaned = part.strip(" \t\n\r•—-")
        if not cleaned or not HAS_SPEECH_RE.search(cleaned):
            continue
        if TAMIL_RUN_RE.fullmatch(cleaned):
            segments.append(("ta", cleaned))
        else:
            segments.append((lang_code, cleaned))
    return segments


def _try_gemini_tts(
    voiceover_text: str,
    tamil_phrase: str,
    lang_code: str,
    work_dir: str,
    prefix: str,
) -> str | None:
    """Attempt single-pass multilingual TTS via gemini-3.8-flash-tts."""
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return None

    clean_tamil = tamil_phrase.replace("vs", " ").replace("•", ",").strip()
    tts_prompt = (
        f"Speak this short language-learning voiceover naturally and warmly in language '{lang_code}', "
        f"pronouncing every Tamil phrase clearly and accurately. After finishing, pause briefly and "
        f"repeat the key Tamil phrase slowly once: '{clean_tamil}'.\n\n"
        f"SCRIPT:\n{voiceover_text}"
    )

    for model_name in GEMINI_TTS_MODELS:
        try:
            resp = requests.post(
                f"{GEMINI_API_BASE}/{model_name}:generateContent?key={api_key}",
                json={
                    "contents": [{"parts": [{"text": tts_prompt}]}],
                    "generationConfig": {
                        "responseModalities": ["AUDIO"],
                        "speechConfig": {
                            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Aoede"}}
                        },
                    },
                },
                timeout=75,
            )
            if not resp.ok:
                print(f"[TTS WARN] {model_name} HTTP {resp.status_code}: {resp.text[:160]}")
                continue

            data = resp.json()
            parts = (((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
            inline = next((p.get("inlineData") for p in parts if p.get("inlineData")), None)
            if not inline or not inline.get("data"):
                continue

            mime = str(inline.get("mimeType", "audio/L16;rate=24000")).lower()
            raw_bytes = base64.b64decode(inline["data"])
            final_m4a = os.path.join(work_dir, f"{prefix}_final.m4a")

            if "l16" in mime or "pcm" in mime:
                rate_match = re.search(r"rate=(\d+)", mime)
                sample_rate = rate_match.group(1) if rate_match else "24000"
                raw_pcm = os.path.join(work_dir, f"{prefix}_gemini.pcm")
                with open(raw_pcm, "wb") as f:
                    f.write(raw_bytes)
                cmd = [
                    "ffmpeg", "-y",
                    "-f", "s16le", "-ar", sample_rate, "-ac", "1", "-i", raw_pcm,
                    "-af", "aresample=44100,aformat=channel_layouts=stereo,loudnorm",
                    "-c:a", "aac", "-b:a", "128k", final_m4a,
                ]
            else:
                ext = "wav" if "wav" in mime else ("mp3" if "mp3" in mime or "mpeg" in mime else "ogg")
                raw_audio = os.path.join(work_dir, f"{prefix}_gemini.{ext}")
                with open(raw_audio, "wb") as f:
                    f.write(raw_bytes)
                cmd = [
                    "ffmpeg", "-y", "-i", raw_audio,
                    "-af", "aresample=44100,aformat=channel_layouts=stereo,loudnorm",
                    "-c:a", "aac", "-b:a", "128k", final_m4a,
                ]

            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"[TTS] Generated via {model_name}")
            return final_m4a
        except Exception as exc:
            print(f"[TTS WARN] {model_name} failed: {exc}")

    return None


def _build_edge_tts_fallback(
    voiceover_text: str,
    tamil_phrase: str,
    lang_code: str,
    work_dir: str,
    prefix: str,
) -> str:
    """Fallback bilingual edge-tts with inline ta-IN voice switching."""
    segments = _split_script_segments(voiceover_text, lang_code)
    clean_tamil = tamil_phrase.replace("vs", " ").replace("•", ",").strip()
    if clean_tamil:
        segments.append(("ta", clean_tamil))

    if not segments:
        segments = [(lang_code, voiceover_text)]

    seg_files: list[str] = []
    for idx, (seg_lang, seg_text) in enumerate(segments):
        seg_mp3 = os.path.join(work_dir, f"{prefix}_seg_{idx:02d}.mp3")
        rate = "-8%" if seg_lang == "ta" else "+2%"
        synthesize_edge_tts(seg_text, seg_lang, seg_mp3, rate=rate)
        seg_files.append(seg_mp3)

    final_m4a = os.path.join(work_dir, f"{prefix}_final.m4a")
    if len(seg_files) == 1:
        subprocess.run(
            ["ffmpeg", "-y", "-i", seg_files[0], "-c:a", "aac", "-b:a", "128k", final_m4a],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        inputs: list[str] = []
        filter_parts: list[str] = []
        concat_labels: list[str] = []
        for idx, path in enumerate(seg_files):
            inputs.extend(["-i", path])
            filter_parts.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm[a{idx}]")
            concat_labels.append(f"[a{idx}]")
        filter_complex = ";".join(filter_parts) + f";{''.join(concat_labels)}concat=n={len(seg_files)}:v=0:a=1[outa]"
        cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[outa]", "-c:a", "aac", "-b:a", "128k", final_m4a]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("[TTS] Generated via edge-tts bilingual fallback")
    return final_m4a


def build_lesson_audio(
    voiceover_text: str,
    tamil_phrase: str,
    lang_code: str,
    work_dir: str,
    prefix: str,
) -> tuple[str, float]:
    """
    Build lesson audio using Gemini TTS primary, falling back seamlessly to
    inline bilingual edge-tts if Gemini TTS is unavailable or rate-limited.
    """
    os.makedirs(work_dir, exist_ok=True)
    final_m4a = _try_gemini_tts(voiceover_text, tamil_phrase, lang_code, work_dir, prefix)
    if not final_m4a:
        final_m4a = _build_edge_tts_fallback(voiceover_text, tamil_phrase, lang_code, work_dir, prefix)
    duration = get_audio_duration(final_m4a)
    return final_m4a, duration
