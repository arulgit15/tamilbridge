"""
4:5 Educational Carousel Renderer (1080x1350) for TamilBridge.
Supports 2 distinct visual themes across Slot 1 (Ivory Editorial) and Slot 4 (Teal/Charcoal Grammar).
"""

import html
import os
from typing import Any
from playwright.sync_api import sync_playwright

from video_renderer import FONT_STACK, LANG_BADGES


W, H = 1080, 1350


def _slide_html(
    lesson: dict[str, Any],
    loc: dict[str, Any],
    lang_code: str,
    slide_idx: int,
    total_slides: int,
    body_html: str,
    theme: str = "ivory",
) -> str:
    badge_label, badge_color = LANG_BADGES.get(lang_code, ("GLOBAL -> தமிழ்", "#146C78"))
    lesson_id = html.escape(str(lesson.get("lesson_id", "")))
    is_teal = theme == "teal_dark"
    bg = "#132A2E" if is_teal else "#FAF7F2"
    ink = "#FAF7F2" if is_teal else "#161B18"
    border = "#284B52" if is_teal else "#E5E0D8"
    card_bg = "#1A373D" if is_teal else "#FFFFFF"
    brand_col = "#E6A817" if is_teal else "#C84B31"
    muted = "#B6CFD3" if is_teal else "#5C645E"

    return f"""<!DOCTYPE html>
<html lang="{lang_code}">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {W}px; height: {H}px;
    background: {bg}; color: {ink};
    font-family: {FONT_STACK};
    position: relative; overflow: hidden;
  }}
  .border {{ position: absolute; inset: 26px; border: 2px solid {border}; border-radius: 28px; }}
  .top {{
    position: absolute; top: 68px; left: 74px; right: 74px;
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 24px; border-bottom: 2px solid {border};
  }}
  .brand {{ font-size: 26px; font-weight: 800; letter-spacing: 2px; color: {brand_col}; }}
  .meta-right {{ display: flex; align-items: center; gap: 16px; }}
  .pill {{
    background: {badge_color}; color: #fff;
    padding: 8px 20px; border-radius: 999px; font-size: 22px; font-weight: 700;
  }}
  .counter {{ font-size: 22px; color: {muted}; font-weight: 700; }}
  .content {{
    position: absolute; top: 175px; left: 74px; right: 74px; bottom: 140px;
    display: flex; flex-direction: column; justify-content: center; gap: 28px;
  }}
  .card {{
    background: {card_bg}; border: 2px solid {border};
    border-left: 12px solid {brand_col}; border-radius: 24px;
    padding: 40px; display: flex; flex-direction: column; gap: 20px;
    max-height: 920px; overflow: hidden;
  }}
  .kicker {{ font-size: 22px; font-weight: 800; color: #E6A817; letter-spacing: 1.5px; text-transform: uppercase; }}
  .title {{ font-size: 50px; font-weight: 800; line-height: 1.25; color: {ink}; }}
  .tamil {{ font-size: 62px; font-weight: 800; line-height: 1.35; color: {brand_col}; }}
  .phonetic {{ font-size: 32px; font-weight: 700; color: {"#7DD3FC" if is_teal else "#146C78"}; }}
  .body-text {{ font-size: 29px; line-height: 1.5; color: {"#E7F0F2" if is_teal else "#363D38"}; }}
  .cta-box {{
    background: #C84B31; color: #FFFFFF;
    padding: 26px 32px; border-radius: 18px;
    font-size: 30px; font-weight: 700; text-align: center;
  }}
  .footer {{
    position: absolute; bottom: 56px; left: 74px; right: 74px;
    padding-top: 20px; border-top: 2px solid {border};
    display: flex; justify-content: space-between;
    font-size: 22px; color: {muted}; font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="border"></div>
  <div class="top">
    <div class="brand">TAMILBRIDGE • {lesson_id}</div>
    <div class="meta-right">
      <div class="pill">{html.escape(badge_label)}</div>
      <div class="counter">{slide_idx} / {total_slides}</div>
    </div>
  </div>
  <div class="content">{body_html}</div>
  <div class="footer">
    <span>@tamilbridge.global</span>
    <span>Learn Spoken Tamil From Your Language</span>
  </div>
</body>
</html>"""


def render_carousel(lesson: dict[str, Any], lang_code: str, out_dir: str, slot_num: int = 1) -> list[str]:
    """Render 6 educational slides (1080x1350 PNG) and return their paths."""
    theme = "teal_dark" if slot_num == 4 else "ivory"
    os.makedirs(out_dir, exist_ok=True)
    loc = lesson["localizations"][lang_code]
    onscreen = loc.get("onscreen_text") or {}
    examples = lesson.get("example_sentences") or []
    dialogue = lesson.get("short_dialogue") or []

    tamil_str = str(loc.get("tamil_script", ""))
    phon_str = str(loc.get("pronunciation_guide", ""))
    tamil_px = "44px" if len(tamil_str) > 26 else ("52px" if len(tamil_str) > 16 else "60px")
    phon_px = "25px" if len(phon_str) > 48 else "30px"
    title_px = "42px" if len(str(onscreen.get("hook", ""))) > 48 else "48px"
    ex0 = examples[0] if examples else {"tamil": loc.get("tamil_script", ""), "transliteration": "", "english": lesson.get("english_meaning", "")}
    dlg_html = "".join(
        f"<div style='margin-bottom:14px;'><b>{html.escape(d.get('speaker',''))}:</b> "
        f"<span style='color:#E6A817;font-weight:700;'>{html.escape(d.get('tamil',''))}</span><br/>"
        f"<span style='font-size:24px;'>{html.escape(d.get('transliteration',''))} — {html.escape(d.get('english',''))}</span></div>"
        for d in dialogue[:3]
    ) or f"<div class='body-text'>{html.escape(str(onscreen.get('example', '')))}</div>"

    slides = [
        f"""<div class='card'>
          <div class='kicker'>BEGINNER SPOKEN TAMIL</div>
          <div class='title' style='font-size:{title_px};line-height:1.3;'>{html.escape(str(onscreen.get('hook', loc.get('localized_title', ''))))}</div>
          <div class='tamil' style='font-size:{tamil_px};line-height:1.4;'>{html.escape(tamil_str)}</div>
          <div class='phonetic' style='font-size:{phon_px};line-height:1.45;'>{html.escape(phon_str)}</div>
        </div>
        <div class='cta-box'>SWIPE TO LEARN & PRACTICE →</div>""",
        f"""<div class='card'>
          <div class='kicker'>NATURAL EXPLANATION</div>
          <div class='tamil' style='font-size:52px;'>{html.escape(str(loc.get('tamil_script', '')))}</div>
          <div class='phonetic'>{html.escape(str(loc.get('pronunciation_guide', '')))}</div>
          <div class='body-text'>{html.escape(str(loc.get('natural_explanation', '')))}</div>
        </div>""",
        f"""<div class='card'>
          <div class='kicker'>SPOKEN VS. FORMAL & DIALECTS</div>
          <div class='body-text'><b>Spoken:</b> {html.escape(str(lesson.get('spoken_equivalent', '')))}</div>
          <div class='body-text'><b>Formal:</b> {html.escape(str(lesson.get('formal_equivalent', '')))}</div>
          <div class='body-text'><b>Regional Note:</b> {html.escape(str(lesson.get('regional_variations', '')))}</div>
        </div>""",
        f"""<div class='card'>
          <div class='kicker'>USE IT IN A SENTENCE</div>
          <div class='tamil' style='font-size:50px;'>{html.escape(str(ex0.get('tamil', '')))}</div>
          <div class='phonetic'>{html.escape(str(ex0.get('transliteration', '')))}</div>
          <div class='body-text'><b>Meaning:</b> {html.escape(str(ex0.get('english', '')))}</div>
          <div class='body-text'><b>Avoid Mistake:</b> {html.escape(str(lesson.get('common_mistakes', '')))}</div>
        </div>""",
        f"""<div class='card'>
          <div class='kicker'>REAL MINI DIALOGUE</div>
          <div class='body-text'>{dlg_html}</div>
        </div>""",
        f"""<div class='card'>
          <div class='kicker'>TEST YOURSELF</div>
          <div class='title' style='font-size:42px;'>{html.escape(str(loc.get('quiz_prompt', lesson.get('practice_question', ''))))}</div>
          <div class='body-text'><b>Answer Key:</b> {html.escape(str(lesson.get('answer_key', '')))}</div>
        </div>
        <div class='cta-box'>{html.escape(str(loc.get('cta', 'Save this carousel & follow @tamilbridge.global!')))}</div>""",
    ]

    out_paths: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        for idx, body in enumerate(slides, start=1):
            doc = _slide_html(lesson, loc, lang_code, idx, len(slides), body, theme=theme)
            page.set_content(doc, wait_until="load")
            out_file = os.path.join(out_dir, f"slide_{idx}.png")
            page.screenshot(path=out_file)
            out_paths.append(out_file)
        browser.close()
    return out_paths
