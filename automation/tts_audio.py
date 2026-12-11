"""
Free Neural TTS Audio Engine for TamilBridge.
Uses edge-tts (zero-cost) to synthesize natural narration in the learner's native language
plus clear Tamil (ta-IN) pronunciation audio, normalized with FFmpeg.
"""

import asyncio
import os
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


def build_lesson_audio(
    voiceover_text: str,
    tamil_phrase: str,
    lang_code: str,
    work_dir: str,
    prefix: str,
) -> tuple[str, float]:
    """
    Create combined lesson audio:
      1) Target-language explanation + hook voiceover
      2) Brief 0.35s pause + slow authentic ta-IN Tamil pronunciation repeat
    Returns (final_wav_path, duration_seconds).
    """
    os.makedirs(work_dir, exist_ok=True)
    narration_mp3 = os.path.join(work_dir, f"{prefix}_narration.mp3")
    tamil_mp3 = os.path.join(work_dir, f"{prefix}_tamil.mp3")
    final_m4a = os.path.join(work_dir, f"{prefix}_final.m4a")

    synthesize_speech(voiceover_text, lang_code, narration_mp3, rate="+2%")
    # Clean non-Tamil punctuation for crisp Tamil pronunciation clip
    clean_tamil = tamil_phrase.replace("vs", " ").replace("•", ",")
    synthesize_speech(clean_tamil, "ta", tamil_mp3, rate="-10%")

    # Concatenate: narration + 0.4s silence + authentic Tamil pronunciation repeat
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        narration_mp3,
        "-f",
        "lavfi",
        "-t",
        "0.4",
        "-i",
        "anullsrc=r=44100:cl=stereo",
        "-i",
        tamil_mp3,
        "-filter_complex",
        "[0:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm[a0];"
        "[1:a]aformat=channel_layouts=stereo[sil];"
        "[2:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm[a1];"
        "[a0][sil][a1]concat=n=3:v=0:a=1[outa]",
        "-map",
        "[outa]",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        final_m4a,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    duration = get_audio_duration(final_m4a)
    return final_m4a, duration
