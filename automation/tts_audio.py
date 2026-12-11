"""
Free Neural TTS Audio Engine for TamilBridge.
Splits mixed-script voiceover scripts so target-language text is spoken by the
native voice and every embedded Tamil script segment is spoken inline by ta-IN-PallaviNeural,
preventing silent skips on Tamil Unicode characters.
"""

import asyncio
import os
import re
import subprocess
import edge_tts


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


def synthesize_speech(text: str, lang_code: str, out_path: str, rate: str = "+0%") -> str:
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


def build_lesson_audio(
    voiceover_text: str,
    tamil_phrase: str,
    lang_code: str,
    work_dir: str,
    prefix: str,
) -> tuple[str, float]:
    """
    Create combined lesson audio with inline ta-IN voice switching so zero Tamil words are skipped,
    followed by a brief pause and final slow Tamil pronunciation repeat.
    """
    os.makedirs(work_dir, exist_ok=True)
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
        synthesize_speech(seg_text, seg_lang, seg_mp3, rate=rate)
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

    duration = get_audio_duration(final_m4a)
    return final_m4a, duration
