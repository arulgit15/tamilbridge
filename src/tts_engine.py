"""
Ostrune Neural TTS & Audio Mastering Engine for Tanglish Reels.
Supports:
  - Primary: Google Gemini TTS (gemini-3.8-flash-tts, fallback gemini-3.8-flash-lite-tts)
    speaking mixed Tamil script + English tech terms naturally in one studio voice.
  - Fallback: edge-tts splitting Tamil Unicode spans (ta-IN-PallaviNeural) and
    Indian English segments (en-IN-NeerjaNeural) so Tanglish pronunciation stays natural.
  - Generates per-beat timings + subtle micro-SFX pops + -14 LUFS loudness normalization.
"""

import asyncio
import base64
import os
import re
import subprocess
import wave
import edge_tts
import requests

GEMINI_TTS_MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

TAMIL_RUN_RE = re.compile(r"([\u0B80-\u0BFF]+(?:\s+[\u0B80-\u0BFF]+)*)")
HAS_SPEECH_RE = re.compile(r"[\w\u0B80-\u0BFF]")


def get_audio_duration(path: str) -> float:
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
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())


async def _edge_synth_async(text: str, voice: str, out_path: str, rate: str = "+4%") -> None:
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await comm.save(out_path)


def _synth_gemini_tts(text: str, out_wav: str) -> bool:
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return False

    for model in GEMINI_TTS_MODELS:
        url = f"{GEMINI_API_BASE}/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Aoede"}}
                },
            },
        }
        try:
            resp = requests.post(url, json=payload, timeout=30)
            if not resp.ok:
                continue
            parts = resp.json()["candidates"][0]["content"]["parts"]
            for part in parts:
                inline = part.get("inlineData") or {}
                b64 = inline.get("data")
                if b64:
                    pcm = base64.b64decode(b64)
                    with wave.open(out_wav, "wb") as wf:
                        wf.setnchannels(1)
                        wf.setsampwidth(2)
                        wf.setframerate(24000)
                        wf.writeframes(pcm)
                    return True
        except Exception:
            continue
    return False


def _synth_edge_mixed(text: str, tmp_dir: str, beat_idx: int, out_mp3: str) -> None:
    parts = [p.strip() for p in TAMIL_RUN_RE.split(text) if p and HAS_SPEECH_RE.search(p)]
    if not parts:
        parts = [text]

    seg_files: list[str] = []
    for j, seg in enumerate(parts):
        is_ta = bool(TAMIL_RUN_RE.search(seg))
        voice = "ta-IN-PallaviNeural" if is_ta else "en-IN-NeerjaNeural"
        seg_path = os.path.join(tmp_dir, f"b{beat_idx}_s{j}.mp3")
        asyncio.run(_edge_synth_async(seg, voice, seg_path, rate="+10%"))
        # Normalize chunk to 44.1kHz mono wav and trim edge-tts leading/trailing silence padding
        wav_path = os.path.join(tmp_dir, f"b{beat_idx}_s{j}.wav")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                seg_path,
                "-af",
                "silenceremove=start_periods=1:start_duration=0:start_threshold=-42dB:stop_periods=-1:stop_duration=0.05:stop_threshold=-42dB",
                "-ar",
                "44100",
                "-ac",
                "1",
                wav_path,
            ],
            capture_output=True,
            check=True,
        )
        seg_files.append(wav_path)

    if len(seg_files) == 1:
        subprocess.run(
            ["ffmpeg", "-y", "-i", seg_files[0], "-c:a", "libmp3lame", "-b:a", "192k", out_mp3],
            capture_output=True,
            check=True,
        )
        return

    list_txt = os.path.join(tmp_dir, f"b{beat_idx}_concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for sf in seg_files:
            safe_sf = sf.replace("\\", "/")
            f.write(f"file '{safe_sf}'\n")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "libmp3lame", "-b:a", "192k", out_mp3],
        capture_output=True,
        check=True,
    )


def synthesize_reel_audio(beats: list[dict], out_dir: str) -> tuple[str, list[dict]]:
    """
    Synthesize 4 beat voiceovers, concatenate cleanly with 0.22s pauses,
    overlay subtle beat transition micro-SFX ticks, and master to -14 LUFS.
    Returns (mastered_mp3_path, beat_timings).
    """
    audio_dir = os.path.join(out_dir, "audio_tmp")
    os.makedirs(audio_dir, exist_ok=True)

    beat_wavs: list[str] = []
    beat_timings: list[dict] = []
    cursor = 0.0
    pause_sec = 0.14

    # Build silent spacer once
    silence_wav = os.path.join(audio_dir, "pause.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(pause_sec), silence_wav],
        capture_output=True,
        check=True,
    )

    used_engine = "edge-tts"
    for idx, beat in enumerate(beats):
        vo_text = str(beat.get("voiceover_phonetic") or beat.get("subtitle_tanglish") or "").strip()
        raw_wav = os.path.join(audio_dir, f"beat_{idx}_raw.wav")
        norm_wav = os.path.join(audio_dir, f"beat_{idx}.wav")

        ok_gem = _synth_gemini_tts(vo_text, raw_wav)
        if ok_gem:
            used_engine = "gemini-tts"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    raw_wav,
                    "-af",
                    "silenceremove=start_periods=1:start_duration=0:start_threshold=-42dB:stop_periods=-1:stop_duration=0.06:stop_threshold=-42dB",
                    "-ar",
                    "44100",
                    "-ac",
                    "1",
                    norm_wav,
                ],
                capture_output=True,
                check=True,
            )
        else:
            edge_mp3 = os.path.join(audio_dir, f"beat_{idx}_edge.mp3")
            _synth_edge_mixed(vo_text, audio_dir, idx, edge_mp3)
            subprocess.run(
                ["ffmpeg", "-y", "-i", edge_mp3, "-ar", "44100", "-ac", "1", norm_wav],
                capture_output=True,
                check=True,
            )

        dur = max(2.2, get_audio_duration(norm_wav))
        start_t = round(cursor, 3)
        end_t = round(cursor + dur + (pause_sec if idx < len(beats) - 1 else 0.35), 3)
        beat_timings.append({
            "index": idx,
            "label": beat.get("label", f"BEAT {idx + 1}"),
            "start": start_t,
            "end": end_t,
            "duration": round(end_t - start_t, 3),
            "on_screen_text": beat.get("on_screen_text", ""),
            "subtitle_tanglish": beat.get("subtitle_tanglish", ""),
            "metric_badge": beat.get("metric_badge", ""),
        })
        cursor = end_t
        beat_wavs.append(norm_wav)

    # Concatenate all beats with pauses + subtle end hold
    tail_wav = os.path.join(audio_dir, "tail.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.35", tail_wav],
        capture_output=True,
        check=True,
    )
    concat_txt = os.path.join(audio_dir, "all_beats.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for i, bw in enumerate(beat_wavs):
            safe_bw = bw.replace("\\", "/")
            f.write(f"file '{safe_bw}'\n")
            if i < len(beat_wavs) - 1:
                f.write(f"file '{silence_wav.replace(chr(92), '/')}'\n")
            else:
                f.write(f"file '{tail_wav.replace(chr(92), '/')}'\n")

    merged_wav = os.path.join(audio_dir, "merged_vo.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, merged_wav],
        capture_output=True,
        check=True,
    )

    # Synthesize subtle micro-SFX tick/pop at beat 2, 3, 4 starts and mix gently (-24 dB)
    mastered_mp3 = os.path.join(out_dir, "voiceover.mp3")
    pop_wav = os.path.join(audio_dir, "pop.wav")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=880:duration=0.055",
            "-af",
            "afade=t=out:st=0.01:d=0.045,volume=0.06",
            "-ar",
            "44100",
            "-ac",
            "1",
            pop_wav,
        ],
        capture_output=True,
        check=True,
    )

    # Gentle tempo trim only if Gemini TTS still runs past 33s
    tempo_filter = ""
    if cursor > 33.0:
        tempo = min(1.18, round(cursor / 29.0, 3))
        tempo_filter = f"atempo={tempo},"
        cursor = round(cursor / tempo, 3)
        for bt in beat_timings:
            bt["start"] = round(bt["start"] / tempo, 3)
            bt["end"] = round(bt["end"] / tempo, 3)
            bt["duration"] = round(bt["end"] - bt["start"], 3)

    if len(beat_timings) >= 2:
        inputs = ["-i", merged_wav]
        filter_parts = []
        mix_labels = ["[0:a]"]
        for k, bt in enumerate(beat_timings[1:], start=1):
            inputs.extend(["-i", pop_wav])
            delay_ms = max(0, int(bt["start"] * 1000))
            lbl = f"[p{k}]"
            filter_parts.append(f"[{k}:a]adelay={delay_ms}|{delay_ms}{lbl}")
            mix_labels.append(lbl)
        filter_complex = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0,{tempo_filter}loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
        subprocess.run(
            ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k", mastered_mp3],
            capture_output=True,
            check=True,
        )
    else:
        subprocess.run(
            ["ffmpeg", "-y", "-i", merged_wav, "-af", f"{tempo_filter}loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "libmp3lame", "-b:a", "192k", mastered_mp3],
            capture_output=True,
            check=True,
        )

    print(f"[TTS] Synthesized {len(beats)} beat(s) via {used_engine} | Total={round(cursor, 2)}s | -14 LUFS")
    return mastered_mp3, beat_timings
