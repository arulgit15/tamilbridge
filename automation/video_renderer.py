"""
8-Beat Retention-Engineered 9:16 Vertical Reel Renderer for TamilBridge (English -> Tamil).
Implements the 2-3 second visual change rule (8 distinct beats instead of 4 slow slides),
kinetic keyword highlighting in captions, Hook-POV + Cheat-Sheet Payoff, and DM-share/save loops.
"""

import html
import os
import re
import subprocess
from typing import Any
from playwright.sync_api import sync_playwright


W, H = 1080, 1920

SLOT_SERIES = {
    2: ("SPOKEN TAMIL", "#146C78", "classic_ivory"),
    3: ("SPOKEN VS TEXTBOOK", "#C84B31", "split_contrast"),
    5: ("3-SECOND QUIZ", "#E6A817", "dark_quiz"),
}

FONT_STACK = "'Noto Sans Tamil', 'Nirmala UI', 'Latha', 'Plus Jakarta Sans', 'Noto Sans', 'Segoe UI', sans-serif"
TAMIL_INLINE_RE = re.compile(r"([\u0B80-\u0BFF]+(?:\s+[\u0B80-\u0BFF]+)*)")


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
        end = _format_srt_ts(float(item.get("end", 3)))
        text = str(item.get("text", "")).strip()
        lines.append(f"{idx}\n{start} --> {end}\n{text}\n")
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return srt_path


def _highlight_subtitle(text: str, accent_hex: str) -> str:
    """Highlight Tamil script & quoted keywords inside the subtitle pill for silent viewers."""
    escaped = html.escape(text)
    escaped = re.sub(
        r"&#x27;([^&#]+)&#x27;",
        lambda m: f'<span style="color:{accent_hex};font-weight:800;">&#x27;{m.group(1)}&#x27;</span>',
        escaped,
    )
    escaped = TAMIL_INLINE_RE.sub(
        lambda m: f'<span style="color:{accent_hex};font-weight:800;">{m.group(1)}</span>',
        escaped,
    )
    return escaped


def _chunk_syllables(phonetic: str) -> str:
    parts = [p.strip() for p in re.split(r"•|-", phonetic) if p.strip()]
    if not parts:
        return html.escape(phonetic)
    chips = []
    for idx, p in enumerate(parts[:6]):
        col = "#C84B31" if idx % 2 == 0 else "#146C78"
        chips.append(
            f"<span style='display:inline-block;background:#FAF7F2;border:2px solid {col};"
            f"color:{col};padding:10px 20px;border-radius:14px;font-size:32px;font-weight:800;margin:6px;'>"
            f"{html.escape(p)}</span>"
        )
    return "".join(chips)


def _build_beat_html(
    lesson: dict[str, Any],
    loc: dict[str, Any],
    beat_idx: int,
    total_beats: int,
    subtitle_line: str,
    series_label: str,
    series_color: str,
    style_variant: str,
) -> str:
    onscreen = loc.get("onscreen_text") or {}
    hook = html.escape(str(onscreen.get("hook", loc.get("localized_title", ""))))
    hero_tamil = html.escape(str(onscreen.get("hero_tamil", loc.get("tamil_script", ""))))
    phonetic = str(onscreen.get("phonetic", loc.get("pronunciation_guide", "")))
    phonetic_esc = html.escape(phonetic)
    example_txt = html.escape(str(onscreen.get("example", "")))
    quiz = html.escape(str(onscreen.get("quiz", loc.get("quiz_prompt", ""))))
    explanation = html.escape(str(loc.get("natural_explanation", "")))
    cta = html.escape(str(loc.get("cta", "Send to a friend learning Tamil & save!")))

    spoken = html.escape(str(lesson.get("spoken_equivalent", hero_tamil)))
    formal = html.escape(str(lesson.get("formal_equivalent", "Textbook Tamil")))
    regional = html.escape(str(lesson.get("regional_variations", "")))
    examples = lesson.get("example_sentences") or []
    ex0 = examples[0] if examples else {}
    ex_tamil = html.escape(str(ex0.get("tamil", "")))
    ex_en = html.escape(str(ex0.get("english", example_txt)))
    dialogue = lesson.get("short_dialogue") or []

    progress_pct = int(((beat_idx + 1) / total_beats) * 100)
    is_dark = style_variant == "dark_quiz"

    tamil_size = "46px" if len(hero_tamil) > 28 else ("56px" if len(hero_tamil) > 18 else "68px")
    explain_size = "25px" if len(explanation) > 135 else "29px"
    sub_size = "26px" if len(subtitle_line) > 65 else "32px"

    bg_page = "#161B18" if is_dark else "#FAF7F2"
    border_col = "#2E3631" if is_dark else "#E5E0D8"
    card_bg = "#1F2622" if is_dark else "#FFFFFF"
    ink_col = "#FAF7F2" if is_dark else "#161B18"
    muted_col = "#A7B0AA" if is_dark else "#5C645E"
    tamil_col = "#E6A817" if is_dark else "#C84B31"
    sub_bg = "#C84B31" if is_dark else "#161B18"
    sub_accent = "#FAF7F2" if is_dark else "#E6A817"
    card_accent = "#E6A817" if is_dark else ("#146C78" if style_variant == "split_contrast" else "#C84B31")

    sub_rich = _highlight_subtitle(subtitle_line, sub_accent)

    # 8 Fast Visual Beats (~2.5s each) aligned with retention psychology
    if beat_idx == 0:
        # Beat 1: Scroll-Stop Mistake/POV Hook (No dry academic ID!)
        stage_body = f"""
          <div class="pill-tag" style="background:#C84B31;color:#fff;">WAIT BEFORE YOU SAY THIS</div>
          <div class="hook-big">{hook}</div>
          <div class="tamil-hero">{hero_tamil}</div>
        """
    elif beat_idx == 1:
        # Beat 2: Awkward Textbook Contrast
        stage_body = f"""
          <div class="pill-tag" style="background:#FEF2F2;color:#B91C1C;">TEXTBOOK (SOUNDS STIFF)</div>
          <div class="contrast-bad">{formal}</div>
          <div class="explain-box">{explanation}</div>
        """
    elif beat_idx == 2:
        # Beat 3: Real Spoken Tamil Reveal
        stage_body = f"""
          <div class="pill-tag" style="background:#146C78;color:#fff;">SAY THIS INSTEAD</div>
          <div class="tamil-hero" style="font-size:{tamil_size};">{hero_tamil}</div>
          <div class="contrast-good">{spoken}</div>
        """
    elif beat_idx == 3:
        # Beat 4: Chunked Syllable Breakdown
        stage_body = f"""
          <div class="pill-tag" style="background:#E6A817;color:#161B18;">PRONOUNCE IT CLEANLY</div>
          <div class="tamil-hero" style="font-size:{tamil_size};">{hero_tamil}</div>
          <div style="display:flex;flex-wrap:wrap;gap:4px;">{_chunk_syllables(phonetic)}</div>
        """
    elif beat_idx == 4:
        # Beat 5: Real-Life POV Scenario / Dialogue
        if dialogue:
            bubbles = "".join(
                f"<div class='bubble'><b>{html.escape(d.get('speaker',''))}:</b> "
                f"<span style='color:#C84B31;font-weight:800;'>{html.escape(d.get('tamil',''))}</span>"
                f"<div style='font-size:24px;color:#146C78;margin-top:6px;'>{html.escape(d.get('english',''))}</div></div>"
                for d in dialogue[:2]
            )
        else:
            bubbles = f"<div class='example-card'>{ex_tamil}<div style='font-size:26px;color:#146C78;margin-top:10px;'>{ex_en}</div></div>"
        stage_body = f"""
          <div class="pill-tag" style="background:#146C78;color:#fff;">REAL LIFE POV</div>
          {bubbles}
        """
    elif beat_idx == 5:
        # Beat 6: Active Recall Challenge (Watch-Time Hold)
        stage_body = f"""
          <div class="pill-tag" style="background:#E6A817;color:#161B18;">YOUR TURN (SAY IT OUT LOUD)</div>
          <div class="hook-big" style="font-size:46px;">{quiz}</div>
          <div class="phonetic">Say it before the answer flips...</div>
        """
    elif beat_idx == 6:
        # Beat 7: Screenshot Cheat-Sheet (Drives Saves!)
        reg_note = f"<div class='explain-box' style='font-size:23px;'><b>Note:</b> {regional}</div>" if regional else ""
        stage_body = f"""
          <div class="pill-tag" style="background:#146C78;color:#fff;">SAVE THIS CHEAT SHEET</div>
          <div class="tamil-hero" style="font-size:{tamil_size};">{hero_tamil}</div>
          <div class="phonetic">{phonetic_esc}</div>
          {reg_note}
        """
    else:
        # Beat 8: DM Share + Comment Loop CTA
        stage_body = f"""
          <div class="pill-tag" style="background:#C84B31;color:#fff;">DON'T LEARN ALONE</div>
          <div class="hook-big" style="font-size:46px;">{hook}</div>
          <div class="cta-bar">{cta}</div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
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
  .series-badge {{
    background: {series_color}; color: #FFFFFF;
    padding: 12px 24px; border-radius: 999px; font-size: 22px; font-weight: 800; letter-spacing: 0.5px;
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
    padding: 10px 22px; border-radius: 12px; font-size: 22px; font-weight: 800; letter-spacing: 1px;
  }}
  .hook-big {{ font-size: 52px; line-height: 1.25; font-weight: 800; color: {ink_col}; }}
  .tamil-hero {{ font-size: {tamil_size}; line-height: 1.32; font-weight: 800; color: {tamil_col}; padding: 6px 0; }}
  .phonetic {{ font-size: 32px; line-height: 1.38; font-weight: 700; color: {"#7DD3FC" if is_dark else "#146C78"}; }}
  .explain-box {{
    font-size: {explain_size}; line-height: 1.45; color: #363D38;
    background: #FAF7F2; padding: 22px 26px; border-radius: 20px;
  }}
  .example-card {{
    font-size: 36px; line-height: 1.4; font-weight: 700; color: #161B18;
    background: #FAF7F2; border-left: 8px solid #146C78;
    padding: 24px 28px; border-radius: 18px;
  }}
  .contrast-bad {{
    font-size: 30px; color: #B91C1C; background: #FEF2F2;
    padding: 20px 26px; border-radius: 16px; font-weight: 700; text-decoration: line-through;
  }}
  .contrast-good {{
    font-size: 32px; color: #0F766E; background: #F0FDFA; border-left: 8px solid #146C78;
    padding: 20px 26px; border-radius: 16px; font-weight: 700;
  }}
  .bubble {{
    font-size: 30px; background: #FAF7F2; color: #161B18; padding: 22px 26px;
    border-radius: 20px; border: 1px solid #E5E0D8;
  }}
  .cta-bar {{
    background: #146C78; color: #FFFFFF; padding: 26px 32px; border-radius: 20px;
    font-size: 30px; font-weight: 800; text-align: center;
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
    <div class="series-badge">{html.escape(series_label)}</div>
  </div>
  <div class="stage-card">{stage_body}</div>
  <div class="subtitle-box">{sub_rich}</div>
  <div class="progress-wrap"><div class="progress-fill"></div></div>
  <div class="footer-note">
    <span>@tamilbridge</span>
    <span>Real Spoken Tamil in Plain English</span>
  </div>
</body>
</html>"""


def render_reel_video(
    lesson: dict[str, Any],
    audio_path: str,
    audio_duration: float,
    out_mp4_path: str,
    out_srt_path: str,
    work_dir: str,
    slot_num: int = 2,
) -> tuple[str, str]:
    """Render 8 dynamic visual beats in Chromium and compile into 1080x1920 MP4 + synced SRT."""
    series_label, series_color, style_variant = SLOT_SERIES.get(slot_num, ("SPOKEN TAMIL", "#146C78", "classic_ivory"))
    loc = lesson["localizations"]["en"]
    total_dur = max(audio_duration, 16.0)
    beat_weights = [0.11, 0.12, 0.14, 0.13, 0.15, 0.11, 0.13, 0.11]

    raw_subs = loc.get("subtitles") or []
    texts = [str(s.get("text", "")).strip() for s in raw_subs if str(s.get("text", "")).strip()]

    onscreen = loc.get("onscreen_text") or {}
    default_8_texts = [
        str(onscreen.get("hook", loc.get("localized_title", ""))),
        f"Textbook: {lesson.get('formal_equivalent', '')}",
        f"Real spoken Tamil: {loc.get('tamil_script', '')}",
        f"Say it: {loc.get('pronunciation_guide', '')}",
        str(onscreen.get("example", lesson.get("english_meaning", ""))),
        str(onscreen.get("quiz", lesson.get("practice_question", ""))),
        f"Save this: {loc.get('tamil_script', '')} ({lesson.get('transliteration', '')})",
        str(loc.get("cta", "Send to a friend & comment 'PART 2'!")),
    ]
    while len(texts) < 8:
        texts.append(default_8_texts[len(texts)])

    synced_subtitles: list[dict[str, Any]] = []
    cursor = 0.0
    for txt, w in zip(texts[:8], beat_weights):
        end_t = cursor + total_dur * w
        synced_subtitles.append({"start": cursor, "end": end_t, "text": txt})
        cursor = end_t
    write_srt(synced_subtitles, out_srt_path)

    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(os.path.dirname(out_mp4_path), exist_ok=True)

    frame_paths: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        for idx in range(8):
            sub_txt = str(synced_subtitles[idx].get("text", ""))
            doc = _build_beat_html(lesson, loc, idx, 8, sub_txt, series_label, series_color, style_variant)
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
