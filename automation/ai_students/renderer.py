"""
Playwright + FFmpeg 9:16 Vertical Reel Renderer for AI Students & Parents.
Distinct Visual Identity:
  - Deep Navy (#0F172A) + Slate (#1E293B) + Electric Cyan (#06B6D4) + Amber (#F59E0B)
  - 8 structured visual beats inside Instagram 4:5 grid-safe center zone (top 290px..1410px)
  - Subtitle keyword highlighting with XSS-safe HTML escaping and zero text overflow
"""

import html
import math
import os
import re
import subprocess
from typing import Any

from playwright.sync_api import sync_playwright


FONT_STACK = (
    "'Noto Sans', 'Inter', 'Segoe UI', 'Liberation Sans', sans-serif"
)
MONO_STACK = (
    "'JetBrains Mono', 'Fira Code', 'Consolas', 'Liberation Mono', monospace"
)


def _format_srt_time(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def write_srt(segments: list[tuple[float, float, str]], out_srt_path: str) -> None:
    os.makedirs(os.path.dirname(out_srt_path), exist_ok=True)
    lines: list[str] = []
    for idx, (start, end, text) in enumerate(segments, start=1):
        lines.append(f"{idx}\n{_format_srt_time(start)} --> {_format_srt_time(end)}\n{text.strip()}\n")
    with open(out_srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def _style_subtitle(text: str) -> str:
    """Escape HTML first, then highlight 'single-quoted' phrases in Cyan without attribute collisions."""
    safe = html.escape(text.strip(), quote=True)
    return re.sub(
        r"&#x27;([^&#]{2,60})&#x27;",
        r'<span style="color:#38BDF8;font-weight:800;">\1</span>',
        safe,
    )


def _compute_beat_timings(subtitles: list[str], audio_duration: float) -> list[tuple[float, float, str]]:
    total_dur = max(float(audio_duration), 18.0)
    weights = [max(4, len(s.split())) for s in subtitles]
    total_weight = sum(weights)
    timings: list[tuple[float, float, str]] = []
    cursor = 0.0
    for idx, (sub, w) in enumerate(zip(subtitles, weights)):
        if idx == len(subtitles) - 1:
            end = total_dur
        else:
            dur = total_dur * (w / total_weight)
            end = min(total_dur, cursor + max(1.6, dur))
        timings.append((cursor, end, sub))
        cursor = end
    return timings


def _clamp_font(text: str, large: int, medium: int, compact: int) -> int:
    n = len(text or "")
    if n <= 65:
        return large
    if n <= 125:
        return medium
    return compact


def _build_card_body_html(packet: dict[str, Any], beat_idx: int) -> str:
    hook = html.escape(str(packet.get("hook", "")))
    wrong_way = html.escape(str(packet.get("wrong_way", "")))
    smart_prompt = html.escape(str(packet.get("smart_prompt", "")))
    real_outcome = html.escape(str(packet.get("real_outcome", "")))
    takeaway = html.escape(str(packet.get("takeaway", "")))
    cta = html.escape(str(packet.get("cta", "")))
    grade = html.escape(str(packet.get("target_grade", "Grades 5-12")))

    if beat_idx == 0:
        fs = _clamp_font(packet.get("hook", ""), 56, 48, 40)
        return f"""
        <div class="badge badge-amber">01 / WAKE-UP CALL • {grade.upper()}</div>
        <div class="hero-copy" style="font-size:{fs}px;">{hook}</div>
        <div class="callout-strip">
          <span class="dot-cyan"></span>
          <span>Stop memorizing blindly. Learn how AI actually builds mastery.</span>
        </div>
        """

    if beat_idx == 1:
        fs = _clamp_font(packet.get("wrong_way", ""), 42, 36, 31)
        return f"""
        <div class="badge badge-red">02 / THE COPY-PASTE TRAP</div>
        <div class="prompt-box prompt-red">
          <div class="prompt-label red-text">✕ DON'T TYPE THIS PROMPT</div>
          <div class="prompt-text" style="font-size:{fs}px;">“{wrong_way}”</div>
        </div>
        <div class="mini-note">Why it fails: AI thinks for the student, so exam recall stays near zero.</div>
        """

    if beat_idx == 2:
        fs = _clamp_font(packet.get("smart_prompt", ""), 40, 34, 29)
        return f"""
        <div class="badge badge-cyan">03 / USE THIS SMART PROMPT</div>
        <div class="prompt-box prompt-cyan">
          <div class="prompt-label cyan-text">✓ ACTIVE LEARNING PROMPT</div>
          <div class="prompt-text mono" style="font-size:{fs}px;">“{smart_prompt}”</div>
        </div>
        <div class="mini-note">Turns AI from an answer machine into a 1-on-1 patient tutor.</div>
        """

    if beat_idx == 3:
        return f"""
        <div class="badge badge-cyan">04 / WHY THIS PROMPT WORKS</div>
        <div class="step-list">
          <div class="step-item">
            <span class="step-num">1</span>
            <div>
              <div class="step-title">Assigns a Tutor Role</div>
              <div class="step-desc">Forces grade-level clarity instead of college jargon.</div>
            </div>
          </div>
          <div class="step-item">
            <span class="step-num">2</span>
            <div>
              <div class="step-title">Guides Step-by-Step</div>
              <div class="step-desc">Explains the 'why' before revealing the full shortcut.</div>
            </div>
          </div>
          <div class="step-item">
            <span class="step-num">3</span>
            <div>
              <div class="step-title">Tests Real Understanding</div>
              <div class="step-desc">Verifies memory with quick follow-up questions.</div>
            </div>
          </div>
        </div>
        """

    if beat_idx == 4:
        fs = _clamp_font(packet.get("real_outcome", ""), 44, 38, 32)
        return f"""
        <div class="badge badge-emerald">05 / REAL STUDENT OUTCOME</div>
        <div class="prompt-box prompt-emerald">
          <div class="prompt-label emerald-text">★ WHAT CHANGES IN 7 DAYS</div>
          <div class="prompt-text" style="font-size:{fs}px;">{real_outcome}</div>
        </div>
        <div class="mini-note">Faster homework, stronger confidence, and zero blanking out in exams.</div>
        """

    if beat_idx == 5:
        fs = _clamp_font(packet.get("takeaway", ""), 48, 42, 36)
        return f"""
        <div class="badge badge-amber">06 / THE CORE RULE</div>
        <div class="rule-quote" style="font-size:{fs}px;">“{takeaway}”</div>
        <div class="pill-row">
          <span class="tag-pill">No Lazy Shortcuts</span>
          <span class="tag-pill">Guided Practice</span>
        </div>
        """

    if beat_idx == 6:
        fs_w = _clamp_font(packet.get("wrong_way", ""), 28, 25, 22)
        fs_s = _clamp_font(packet.get("smart_prompt", ""), 30, 26, 23)
        return f"""
        <div class="badge badge-cyan">07 / SAVE THIS CHEAT SHEET</div>
        <div class="compare-grid">
          <div class="compare-card compare-bad">
            <div class="compare-head red-text">✕ AVOID</div>
            <div class="compare-copy" style="font-size:{fs_w}px;">{wrong_way}</div>
          </div>
          <div class="compare-card compare-good">
            <div class="compare-head cyan-text">✓ USE THIS</div>
            <div class="compare-copy mono" style="font-size:{fs_s}px;">{smart_prompt}</div>
          </div>
        </div>
        """

    fs = _clamp_font(packet.get("cta", ""), 42, 36, 31)
    return f"""
    <div class="badge badge-amber">08 / SHARE & SAVE</div>
    <div class="hero-copy" style="font-size:{fs}px;">{cta}</div>
    <div class="cta-actions">
      <div class="cta-pill cta-primary">SAVE FOR HOMEWORK</div>
      <div class="cta-pill cta-secondary">FOLLOW FOR DAILY AI SKILLS</div>
    </div>
    """


def _render_beat_html(packet: dict[str, Any], beat_idx: int, slot_num: int) -> str:
    subtitles = packet.get("subtitles", [])
    sub_text = subtitles[beat_idx] if beat_idx < len(subtitles) else ""
    styled_sub = _style_subtitle(sub_text)
    sub_font = 38 if len(sub_text) <= 58 else (33 if len(sub_text) <= 90 else 29)

    pillar = html.escape(str(packet.get("pillar", "AI Skills")))
    topic_id = html.escape(str(packet.get("id", "AI-001")))
    card_inner = _build_card_body_html(packet, beat_idx)

    segments_html = "".join(
        f'<div class="seg {"seg-active" if i <= beat_idx else ""}"></div>'
        for i in range(8)
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: #0F172A;
    color: #F8FAFC;
    font-family: {FONT_STACK};
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1920px;
    background:
      radial-gradient(circle at 82% 20%, rgba(6, 182, 212, 0.22) 0%, rgba(15, 23, 42, 0) 48%),
      radial-gradient(circle at 18% 76%, rgba(245, 158, 11, 0.16) 0%, rgba(15, 23, 42, 0) 50%),
      linear-gradient(165deg, #090F1E 0%, #0F172A 52%, #111D35 100%);
  }}
  .grid-overlay {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(56, 189, 248, 0.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(56, 189, 248, 0.045) 1px, transparent 1px);
    background-size: 64px 64px;
    pointer-events: none;
  }}
  /* IG 4:5 Profile Grid Safe Band: y = 290..1410 */
  .top-bar {{
    position: absolute;
    top: 295px;
    left: 72px;
    right: 72px;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .brand-chip {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 10px 22px;
    border-radius: 999px;
    background: rgba(30, 41, 59, 0.92);
    border: 1.5px solid rgba(6, 182, 212, 0.55);
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 1.1px;
    color: #E2E8F0;
  }}
  .brand-dot {{
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #06B6D4;
    box-shadow: 0 0 12px #06B6D4;
  }}
  .meta-tag {{
    font-size: 21px;
    font-weight: 700;
    color: #38BDF8;
    background: rgba(6, 182, 212, 0.12);
    border: 1px solid rgba(6, 182, 212, 0.35);
    padding: 9px 18px;
    border-radius: 999px;
  }}
  .stage-card {{
    position: absolute;
    top: 382px;
    left: 72px;
    width: 936px;
    height: 760px;
    padding: 50px 52px;
    border-radius: 36px;
    background: rgba(30, 41, 59, 0.92);
    border: 2px solid rgba(56, 189, 248, 0.34);
    box-shadow: 0 28px 70px rgba(0, 0, 0, 0.52);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }}
  .badge {{
    align-self: flex-start;
    padding: 10px 22px;
    border-radius: 14px;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 1.3px;
    text-transform: uppercase;
  }}
  .badge-amber {{ background: rgba(245, 158, 11, 0.18); color: #FBBF24; border: 1.5px solid rgba(245, 158, 11, 0.55); }}
  .badge-cyan {{ background: rgba(6, 182, 212, 0.18); color: #38BDF8; border: 1.5px solid rgba(6, 182, 212, 0.55); }}
  .badge-red {{ background: rgba(239, 68, 68, 0.18); color: #FCA5A5; border: 1.5px solid rgba(239, 68, 68, 0.55); }}
  .badge-emerald {{ background: rgba(16, 185, 129, 0.18); color: #6EE7B7; border: 1.5px solid rgba(16, 185, 129, 0.55); }}
  .hero-copy {{
    font-weight: 800;
    line-height: 1.24;
    color: #F8FAFC;
    overflow-wrap: break-word;
  }}
  .callout-strip {{
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px 24px;
    border-radius: 20px;
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.25);
    font-size: 26px;
    font-weight: 600;
    color: #CBD5E1;
  }}
  .dot-cyan {{
    width: 14px;
    height: 14px;
    flex-shrink: 0;
    border-radius: 50%;
    background: #F59E0B;
  }}
  .prompt-box {{
    padding: 34px 36px;
    border-radius: 24px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .prompt-red {{ background: rgba(127, 29, 29, 0.28); border: 2px solid rgba(239, 68, 68, 0.65); }}
  .prompt-cyan {{ background: rgba(8, 51, 68, 0.45); border: 2px solid rgba(6, 182, 212, 0.72); }}
  .prompt-emerald {{ background: rgba(6, 78, 59, 0.35); border: 2px solid rgba(16, 185, 129, 0.65); }}
  .prompt-label {{
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 1.2px;
  }}
  .red-text {{ color: #FCA5A5; }}
  .cyan-text {{ color: #38BDF8; }}
  .emerald-text {{ color: #6EE7B7; }}
  .prompt-text {{
    font-weight: 700;
    line-height: 1.35;
    color: #F8FAFC;
    overflow-wrap: break-word;
  }}
  .mono {{ font-family: {MONO_STACK}; }}
  .mini-note {{
    font-size: 27px;
    font-weight: 600;
    line-height: 1.35;
    color: #CBD5E1;
  }}
  .step-list {{
    display: flex;
    flex-direction: column;
    gap: 24px;
  }}
  .step-item {{
    display: flex;
    align-items: flex-start;
    gap: 22px;
    padding: 20px 24px;
    border-radius: 20px;
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(56, 189, 248, 0.26);
  }}
  .step-num {{
    width: 48px;
    height: 48px;
    border-radius: 14px;
    background: #06B6D4;
    color: #0F172A;
    font-size: 28px;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .step-title {{ font-size: 29px; font-weight: 800; color: #F8FAFC; margin-bottom: 4px; }}
  .step-desc {{ font-size: 24px; font-weight: 500; color: #CBD5E1; line-height: 1.3; }}
  .rule-quote {{
    font-weight: 800;
    line-height: 1.28;
    color: #FBBF24;
    overflow-wrap: break-word;
  }}
  .pill-row {{ display: flex; gap: 16px; flex-wrap: wrap; }}
  .tag-pill {{
    padding: 12px 24px;
    border-radius: 999px;
    background: rgba(6, 182, 212, 0.14);
    border: 1.5px solid rgba(6, 182, 212, 0.45);
    font-size: 23px;
    font-weight: 700;
    color: #E0F2FE;
  }}
  .compare-grid {{
    display: flex;
    flex-direction: column;
    gap: 22px;
  }}
  .compare-card {{
    padding: 24px 28px;
    border-radius: 22px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .compare-bad {{ background: rgba(127, 29, 29, 0.25); border: 1.5px solid rgba(239, 68, 68, 0.55); }}
  .compare-good {{ background: rgba(8, 51, 68, 0.45); border: 2px solid rgba(6, 182, 212, 0.72); }}
  .compare-head {{ font-size: 21px; font-weight: 800; letter-spacing: 1px; }}
  .compare-copy {{ font-weight: 700; color: #F8FAFC; line-height: 1.32; overflow-wrap: break-word; }}
  .cta-actions {{ display: flex; flex-direction: column; gap: 16px; }}
  .cta-pill {{
    padding: 18px 26px;
    border-radius: 18px;
    font-size: 25px;
    font-weight: 800;
    text-align: center;
    letter-spacing: 0.7px;
  }}
  .cta-primary {{ background: #F59E0B; color: #0F172A; }}
  .cta-secondary {{ background: rgba(6, 182, 212, 0.16); color: #38BDF8; border: 1.5px solid rgba(6, 182, 212, 0.55); }}
  .subtitle-box {{
    position: absolute;
    top: 1175px;
    left: 72px;
    width: 936px;
    min-height: 145px;
    max-height: 168px;
    padding: 20px 32px;
    border-radius: 24px;
    background: rgba(15, 23, 42, 0.94);
    border: 2px solid rgba(6, 182, 212, 0.48);
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    font-size: {sub_font}px;
    font-weight: 700;
    line-height: 1.32;
    color: #F8FAFC;
    overflow: hidden;
  }}
  .progress-wrap {{
    position: absolute;
    top: 1365px;
    left: 72px;
    width: 936px;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .seg {{
    flex: 1;
    height: 10px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.25);
  }}
  .seg-active {{
    background: linear-gradient(90deg, #06B6D4, #F59E0B);
  }}
  .footer-id {{
    position: absolute;
    top: 1390px;
    left: 72px;
    right: 72px;
    display: flex;
    justify-content: space-between;
    font-size: 19px;
    font-weight: 600;
    color: #64748B;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid-overlay"></div>
    <div class="top-bar">
      <div class="brand-chip">
        <span class="brand-dot"></span>
        <span>AI FOR STUDENTS</span>
      </div>
      <div class="meta-tag">{pillar} • Beat {beat_idx + 1}/8</div>
    </div>

    <div class="stage-card">
      {card_inner}
    </div>

    <div class="subtitle-box">
      <div>{styled_sub}</div>
    </div>

    <div class="progress-wrap">
      {segments_html}
    </div>

    <div class="footer-id">
      <span>@tamilbridge • Future-Ready Learning</span>
      <span>{topic_id} • Slot {slot_num}</span>
    </div>
  </div>
</body>
</html>"""


def render_ai_reel(
    packet: dict[str, Any],
    audio_path: str,
    audio_duration: float,
    out_mp4_path: str,
    out_srt_path: str,
    work_dir: str,
    slot_num: int = 1,
) -> tuple[str, str]:
    """Render 8 visual PNG beats, build synced SRT, and composite H.264 MP4."""
    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(os.path.dirname(out_mp4_path), exist_ok=True)

    subtitles = list(packet.get("subtitles") or [])
    while len(subtitles) < 8:
        subtitles.append(packet.get("takeaway", "Learn smart AI habits."))
    subtitles = subtitles[:8]

    timings = _compute_beat_timings(subtitles, audio_duration)
    write_srt(timings, out_srt_path)

    frame_paths: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        for beat_idx in range(8):
            html_str = _render_beat_html(packet, beat_idx, slot_num)
            page.set_content(html_str, wait_until="load")
            png_path = os.path.join(work_dir, f"beat_{beat_idx}.png")
            page.screenshot(path=png_path)
            frame_paths.append(png_path)
        browser.close()

    concat_txt = os.path.join(work_dir, "frames.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for png_path, (start, end, _) in zip(frame_paths, timings):
            dur = max(0.5, end - start)
            safe_path = png_path.replace("\\", "/")
            f.write(f"file '{safe_path}'\n")
            f.write(f"duration {dur:.4f}\n")
        last_safe = frame_paths[-1].replace("\\", "/")
        f.write(f"file '{last_safe}'\n")

    total_video_dur = timings[-1][1]
    vf_filter = (
        "fps=30,"
        "scale=1134:2016,"
        "crop=1080:1920:'(iw-ow)/2+16*sin(t*0.7)':'(ih-oh)/2+12*cos(t*0.5)',"
        "format=yuv420p"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        concat_txt,
        "-i",
        audio_path,
        "-vf",
        vf_filter,
        "-t",
        f"{total_video_dur:.3f}",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        out_mp4_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({res.returncode}): {res.stderr[-600:]}")

    return out_mp4_path, out_srt_path
