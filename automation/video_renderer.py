"""
9:16 Vertical Reel Video Renderer for TamilBridge.
Supports 3 distinct visual templates across the 3 daily Reel slots for Meta originality:
  - Slot 2 ('classic_ivory'): Warm Ivory editorial card + audio bar
  - Slot 3 ('split_contrast'): Spoken vs. Formal contrast + dialogue bubbles
  - Slot 5 ('dark_quiz'): High-contrast Dark Charcoal active-recall quiz card
"""

import html
import os
import subprocess
from typing import Any
from playwright.sync_api import sync_playwright


W, H = 1080, 1920

LANG_BADGES = {
    "en": ("EN -> தமிழ்", "#146C78"),
    "ms": ("BM -> தமிழ்", "#0F766E"),
    "fr": ("FR -> தமிழ்", "#1D4ED8"),
    "de": ("DE -> தமிழ்", "#B45309"),
    "ja": ("JP -> தமிழ்", "#BE123C"),
    "ko": ("KR -> தமிழ்", "#4338CA"),
    "si": ("SI -> தமிழ்", "#7E22CE"),
}

SLOT_REEL_STYLE = {
    2: "classic_ivory",
    3: "split_contrast",
    5: "dark_quiz",
}

FONT_STACK = (
    "'Noto Sans Tamil', 'Nirmala UI', 'Latha', "
    "'Noto Sans Sinhala', 'Iskoola Pota', "
    "'Noto Sans JP', 'Yu Gothic UI', "
    "'Noto Sans KR', 'Malgun Gothic', "
    "'Plus Jakarta Sans', 'Noto Sans', 'Segoe UI', sans-serif"
)


def _format_srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    hrs = ms // 3_600_000
    ms %= 3_600_000
    mins = ms // 60_000
    ms %= 60_000
    secs = ms // 1000
    ms %= 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def write_srt(subtitles: list[dict[str, Any]], srt_path: str) -> str:
    os.makedirs(os.path.dirname(srt_path), exist_ok=True)
    lines: list[str] = []
    for idx, item in enumerate(subtitles, start=1):
        start = _format_srt_ts(float(item.get("start", 0)))
        end = _format_srt_ts(float(item.get("end", 4)))
        text = str(item.get("text", "")).strip()
        lines.append(f"{idx}\n{start} --> {end}\n{text}\n")
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return srt_path


def _build_beat_html(
    lesson: dict[str, Any],
    loc: dict[str, Any],
    lang_code: str,
    beat_idx: int,
    total_beats: int,
    subtitle_line: str,
    focus_mode: str,
    style_variant: str,
) -> str:
    badge_label, badge_color = LANG_BADGES.get(lang_code, ("GLOBAL -> தமிழ்", "#146C78"))
    onscreen = loc.get("onscreen_text") or {}
    hook = html.escape(str(onscreen.get("hook", loc.get("localized_title", ""))))
    hero_tamil = html.escape(str(onscreen.get("hero_tamil", loc.get("tamil_script", ""))))
    phonetic = html.escape(str(onscreen.get("phonetic", loc.get("pronunciation_guide", ""))))
    example = html.escape(str(onscreen.get("example", "")))
    quiz = html.escape(str(onscreen.get("quiz", loc.get("quiz_prompt", ""))))
    explanation = html.escape(str(loc.get("natural_explanation", "")))
    cta = html.escape(str(loc.get("cta", "")))
    sub_safe = html.escape(subtitle_line)
    lesson_id = html.escape(str(lesson.get("lesson_id", "")))
    spoken = html.escape(str(lesson.get("spoken_equivalent", "")))
    formal = html.escape(str(lesson.get("formal_equivalent", "")))
    answer = html.escape(str(lesson.get("answer_key", "")))
    progress_pct = int(((beat_idx + 1) / total_beats) * 100)

    is_dark = style_variant == "dark_quiz"
    tamil_size = "48px" if len(hero_tamil) > 28 else ("58px" if len(hero_tamil) > 18 else "68px")
    explain_size = "25px" if len(explanation) > 135 else "29px"
    sub_size = "26px" if len(subtitle_line) > 65 else "32px"
    bg_page = "#161B18" if is_dark else "#FAF7F2"
    border_col = "#2E3631" if is_dark else "#E5E0D8"
    card_bg = "#1F2622" if is_dark else "#FFFFFF"
    ink_col = "#FAF7F2" if is_dark else "#161B18"
    muted_col = "#A7B0AA" if is_dark else "#5C645E"
    tamil_col = "#E6A817" if is_dark else "#C84B31"
    sub_bg = "#C84B31" if is_dark else "#161B18"
    card_accent = "#E6A817" if is_dark else ("#146C78" if style_variant == "split_contrast" else "#C84B31")

    if style_variant == "split_contrast":
        if focus_mode == "hook":
            stage_body = f"""
              <div class="pill-tag" style="background:#146C78;color:#fff;">SPOKEN VS. TEXTBOOK • {lesson_id}</div>
              <div class="hook-big">{hook}</div>
              <div class="contrast-bad">Formal: {formal}</div>
              <div class="contrast-good">Spoken: {spoken}</div>
            """
        elif focus_mode == "drill":
            stage_body = f"""
              <div class="pill-tag">REAL SPOKEN TAMIL</div>
              <div class="tamil-hero">{hero_tamil}</div>
              <div class="phonetic">{phonetic}</div>
              <div class="explain-box">{explanation}</div>
            """
        elif focus_mode == "example":
            dlg = lesson.get("short_dialogue") or []
            bubbles = "".join(
                f"<div class='bubble'><b>{html.escape(d.get('speaker',''))}:</b> {html.escape(d.get('tamil',''))}"
                f"<div style='font-size:24px;color:#146C78;margin-top:6px;'>{html.escape(d.get('english',''))}</div></div>"
                for d in dlg[:2]
            ) or f"<div class='example-card'>{example}</div>"
            stage_body = f"""
              <div class="pill-tag" style="background:#E6A817;color:#161B18;">MINI CONVERSATION</div>
              {bubbles}
            """
        else:
            stage_body = f"""
              <div class="pill-tag" style="background:#C84B31;color:#fff;">SAY IT OUT LOUD</div>
              <div class="hook-big" style="font-size:50px;">{quiz}</div>
              <div class="tamil-hero" style="font-size:62px;">{hero_tamil}</div>
              <div class="cta-bar">{cta}</div>
            """
    elif style_variant == "dark_quiz":
        if focus_mode == "hook":
            stage_body = f"""
              <div class="pill-tag" style="background:#E6A817;color:#161B18;">3-SECOND TAMIL CHALLENGE</div>
              <div class="hook-big">{quiz}</div>
              <div class="tamil-hero">{hero_tamil}</div>
              <div class="phonetic" style="color:#7DD3FC;">Think before the reveal...</div>
            """
        elif focus_mode == "drill":
            stage_body = f"""
              <div class="pill-tag" style="background:#146C78;color:#fff;">ANSWER REVEAL</div>
              <div class="tamil-hero">{hero_tamil}</div>
              <div class="phonetic" style="color:#E6A817;">{phonetic}</div>
              <div class="explain-box" style="background:#161B18;color:#FAF7F2;">{answer}</div>
            """
        elif focus_mode == "example":
            stage_body = f"""
              <div class="pill-tag" style="background:#C84B31;color:#fff;">USE IT TODAY</div>
              <div class="example-card" style="background:#161B18;color:#FAF7F2;border-left-color:#E6A817;">{example}</div>
              <div class="explain-box" style="background:#161B18;color:#D4CFC7;">{explanation}</div>
            """
        else:
            stage_body = f"""
              <div class="pill-tag" style="background:#E6A817;color:#161B18;">DID YOU GET IT?</div>
              <div class="hook-big" style="font-size:48px;">{hook}</div>
              <div class="cta-bar" style="background:#C84B31;">{cta}</div>
            """
    else:
        if focus_mode == "hook":
            stage_body = f"""
              <div class="pill-tag">SPOKEN TAMIL • {lesson_id}</div>
              <div class="hook-big">{hook}</div>
              <div class="tamil-hero">{hero_tamil}</div>
              <div class="phonetic">{phonetic}</div>
            """
        elif focus_mode == "drill":
            stage_body = f"""
              <div class="pill-tag" style="background:#146C78;color:#fff;">LISTEN & REPEAT</div>
              <div class="tamil-hero" style="font-size:80px;">{hero_tamil}</div>
              <div class="phonetic">{phonetic}</div>
              <div class="explain-box">{explanation}</div>
            """
        elif focus_mode == "example":
            stage_body = f"""
              <div class="pill-tag" style="background:#E6A817;color:#161B18;">REAL EXAMPLE</div>
              <div class="tamil-hero" style="font-size:64px;">{hero_tamil}</div>
              <div class="example-card">{example}</div>
              <div class="phonetic">{phonetic}</div>
            """
        else:
            stage_body = f"""
              <div class="pill-tag" style="background:#C84B31;color:#fff;">QUICK RECALL QUIZ</div>
              <div class="hook-big" style="font-size:50px;">{quiz}</div>
              <div class="tamil-hero" style="font-size:64px;">{hero_tamil}</div>
              <div class="cta-bar">{cta}</div>
            """

    return f"""<!DOCTYPE html>
<html lang="{lang_code}">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {W}px; height: {H}px;
    background: {bg_page}; color: {ink_col};
    font-family: {FONT_STACK};
    position: relative; overflow: hidden;
  }}
  .frame-border {{
    position: absolute; inset: 32px;
    border: 2px solid {border_col};
    border-radius: 36px; pointer-events: none;
  }}
  .header {{
    position: absolute; top: 300px; left: 80px; right: 80px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .brand {{ font-size: 30px; font-weight: 800; letter-spacing: 2px; color: {tamil_col}; }}
  .lang-badge {{
    background: {badge_color}; color: #FFFFFF;
    padding: 12px 26px; border-radius: 999px; font-size: 26px; font-weight: 700;
  }}
  .stage-card {{
    position: absolute; top: 390px; left: 72px; right: 72px; height: 790px;
    background: {card_bg}; border: 2px solid {border_col};
    border-left: 14px solid {card_accent}; border-radius: 32px;
    padding: 46px 50px; display: flex; flex-direction: column; justify-content: center; gap: 22px;
    overflow: hidden;
  }}
  .pill-tag {{
    align-self: flex-start; background: #F4EFE6; color: #146C78;
    padding: 10px 22px; border-radius: 12px; font-size: 24px; font-weight: 700; letter-spacing: 1px;
  }}
  .hook-big {{ font-size: 54px; line-height: 1.25; font-weight: 800; color: {ink_col}; }}
  .tamil-hero {{ font-size: {tamil_size}; line-height: 1.32; font-weight: 800; color: {tamil_col}; padding: 8px 0; }}
  .phonetic {{ font-size: 32px; line-height: 1.38; font-weight: 600; color: #146C78; }}
  .explain-box {{
    font-size: {explain_size}; line-height: 1.45; color: #363D38;
    background: #FAF7F2; padding: 22px 26px; border-radius: 20px;
  }}
  .example-card {{
    font-size: 36px; line-height: 1.45; font-weight: 700; color: #161B18;
    background: #FAF7F2; border-left: 8px solid #146C78;
    padding: 26px 30px; border-radius: 18px;
  }}
  .contrast-bad {{
    font-size: 30px; color: #B91C1C; background: #FEF2F2;
    padding: 20px 26px; border-radius: 16px; font-weight: 600;
  }}
  .contrast-good {{
    font-size: 34px; color: #0F766E; background: #F0FDFA; border-left: 8px solid #146C78;
    padding: 22px 26px; border-radius: 16px; font-weight: 700;
  }}
  .bubble {{
    font-size: 32px; background: #FAF7F2; padding: 24px 28px;
    border-radius: 20px; border: 1px solid #E5E0D8;
  }}
  .cta-bar {{
    background: #146C78; color: #FFFFFF; padding: 26px 32px; border-radius: 20px;
    font-size: 32px; font-weight: 700; text-align: center;
  }}
  .subtitle-box {{
    position: absolute; top: 1215px; left: 72px; right: 72px; max-height: 215px; overflow: hidden;
    background: {sub_bg}; color: #FAF7F2;
    padding: 22px 32px; border-radius: 24px;
    font-size: {sub_size}; line-height: 1.38; font-weight: 600; text-align: center;
  }}
  .progress-wrap {{
    position: absolute; top: 1460px; left: 72px; right: 72px;
    height: 12px; background: {border_col}; border-radius: 999px; overflow: hidden;
  }}
  .progress-fill {{ width: {progress_pct}%; height: 100%; background: {tamil_col}; }}
  .footer-note {{
    position: absolute; top: 1495px; left: 72px; right: 72px;
    display: flex; justify-content: space-between;
    font-size: 24px; color: {muted_col}; font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="frame-border"></div>
  <div class="header">
    <div class="brand">TAMILBRIDGE</div>
    <div class="lang-badge">{html.escape(badge_label)}</div>
  </div>
  <div class="stage-card">{stage_body}</div>
  <div class="subtitle-box">{sub_safe}</div>
  <div class="progress-wrap"><div class="progress-fill"></div></div>
  <div class="footer-note">
    <span>@tamilbridge.global</span>
    <span>Learn Spoken Tamil From Your Language</span>
  </div>
</body>
</html>"""


def render_reel_video(
    lesson: dict[str, Any],
    lang_code: str,
    audio_path: str,
    audio_duration: float,
    out_mp4_path: str,
    out_srt_path: str,
    work_dir: str,
    slot_num: int = 2,
) -> tuple[str, str]:
    """Render 4 timed beat PNGs in Chromium and compile into 1080x1920 MP4 + SRT."""
    style_variant = SLOT_REEL_STYLE.get(slot_num, "classic_ivory")
    loc = lesson["localizations"][lang_code]
    total_dur = max(audio_duration, 12.0)
    beat_weights = [0.22, 0.30, 0.26, 0.22]

    raw_subs = loc.get("subtitles") or []
    texts = [str(s.get("text", "")).strip() for s in raw_subs if str(s.get("text", "")).strip()]
    fallback_texts = [
        str(loc.get("localized_title", "")),
        str(loc.get("pronunciation_guide", "")),
        str((loc.get("onscreen_text") or {}).get("example", "")),
        str(loc.get("cta", "")),
    ]
    while len(texts) < 4:
        texts.append(fallback_texts[len(texts)])

    # Scale subtitle timestamps proportionally to actual audio duration so SRT never drifts
    synced_subtitles: list[dict[str, Any]] = []
    cursor = 0.0
    for txt, w in zip(texts[:4], beat_weights):
        end_t = cursor + total_dur * w
        synced_subtitles.append({"start": cursor, "end": end_t, "text": txt})
        cursor = end_t
    write_srt(synced_subtitles, out_srt_path)

    modes = ["hook", "drill", "example", "quiz"]
    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(os.path.dirname(out_mp4_path), exist_ok=True)

    frame_paths: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        for idx, mode in enumerate(modes):
            sub_txt = str(synced_subtitles[idx].get("text", ""))
            doc = _build_beat_html(lesson, loc, lang_code, idx, len(modes), sub_txt, mode, style_variant)
            page.set_content(doc, wait_until="load")
            frame_file = os.path.join(work_dir, f"beat_{idx}.png")
            page.screenshot(path=frame_file)
            frame_paths.append(frame_file)
        browser.close()

    concat_file = os.path.join(work_dir, "frames.txt")
    with open(concat_file, "w", encoding="utf-8") as f:
        for path, w in zip(frame_paths, beat_weights):
            f.write(f"file '{path.replace(chr(92), '/')}'\n")
            f.write(f"duration {total_dur * w:.3f}\n")
        f.write(f"file '{frame_paths[-1].replace(chr(92), '/')}'\n")

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        concat_file,
        "-i",
        audio_path,
        "-vf",
        "fps=30,scale=1134:2016,crop=1080:1920:'(iw-ow)/2+18*sin(t*0.7)':'(ih-oh)/2+14*cos(t*0.5)',format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "23",
        "-c:a",
        "aac",
        "-shortest",
        "-movflags",
        "+faststart",
        out_mp4_path,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out_mp4_path, out_srt_path
