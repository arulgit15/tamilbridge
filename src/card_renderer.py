"""
Ostrune 4:5 Card Renderer (1080x1350) for Instagram & Facebook:
  - 6-8 slide educational Carousels (modern Purple/White/Charcoal + Sketch notes)
  - Single-Image posts (Verified Project Spotlights, Service Cards, Tips, Educational Graphics)
"""

import base64
from functools import lru_cache
import html
import os
from typing import Any

from playwright.sync_api import sync_playwright

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")


@lru_cache(maxsize=1)
def _embedded_assets() -> tuple[str, str]:
    font_css = ""
    for fname, family in [
        ("Caveat-Variable.ttf", "Caveat"),
        ("PatrickHand-Regular.ttf", "Patrick Hand"),
    ]:
        fpath = os.path.join(FONTS_DIR, fname)
        if os.path.exists(fpath):
            b64 = base64.b64encode(open(fpath, "rb").read()).decode("ascii")
            font_css += f"""
            @font-face {{
              font-family: '{family}';
              src: url(data:font/ttf;base64,{b64}) format('truetype');
              font-weight: 400 700;
            }}"""
    logo_path = os.path.join(ASSETS_DIR, "logo.png")
    logo_b64 = ""
    if os.path.exists(logo_path):
        logo_b64 = "data:image/png;base64," + base64.b64encode(open(logo_path, "rb").read()).decode("ascii")
    return font_css, logo_b64


def _base_card_css(font_css: str) -> str:
    return f"""
  {font_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: #FAF8F4;
    color: #18181B;
    font-family: 'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1350px;
    padding: 50px 54px;
    background:
      radial-gradient(ellipse 65% 45% at 12% 10%, rgba(109, 40, 217, 0.13) 0%, transparent 70%),
      radial-gradient(ellipse 55% 45% at 90% 88%, rgba(124, 58, 237, 0.09) 0%, transparent 70%),
      #FAF8F4;
  }}
  .dots {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(109, 40, 217, 0.05) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(109, 40, 217, 0.05) 1px, transparent 1px),
      radial-gradient(rgba(55, 65, 81, 0.24) 1.4px, transparent 1.4px);
    background-size: 120px 120px, 120px 120px, 24px 24px;
  }}
  .frame {{
    position: relative;
    z-index: 2;
    width: 100%;
    height: 100%;
    background: #FFFFFF;
    border: 3px solid #18181B;
    border-radius: 18px;
    box-shadow: 10px 10px 0px #D4D4D8;
    padding: 44px 48px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 18px;
    border-bottom: 2.5px dashed #A1A1AA;
  }}
  .brand {{ display: flex; align-items: center; gap: 14px; }}
  .brand-name {{ font-size: 26px; font-weight: 800; color: #18181B; }}
  .brand-sub {{ font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 800; color: #374151; text-transform: uppercase; }}
  .pill {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 18px;
    font-weight: 800;
    padding: 10px 18px;
    border-radius: 10px;
    border: 2.5px solid #18181B;
    background: #EDE9FE;
    color: #5B21B6;
  }}
  .content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-evenly;
    gap: 20px;
    padding: 20px 0;
  }}
  .eyebrow {{
    align-self: flex-start;
    font-family: 'JetBrains Mono', monospace;
    font-size: 17px;
    font-weight: 800;
    padding: 9px 16px;
    border-radius: 8px;
    border: 2px solid #7C3AED;
    color: #5B21B6;
    background: #EDE9FE;
    text-transform: uppercase;
  }}
  .headline {{
    font-size: 52px;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -1px;
    color: #18181B;
  }}
  .body-txt {{
    font-size: 27px;
    font-weight: 600;
    line-height: 1.42;
    color: #374151;
  }}
  .pt-card {{
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 22px 24px;
    border-radius: 12px;
    border: 2.5px solid #18181B;
    background: #FAF8F4;
    box-shadow: 5px 5px 0px #D4D4D8;
    font-size: 25px;
    font-weight: 700;
    color: #18181B;
    line-height: 1.32;
  }}
  .hand-note {{
    font-family: 'Caveat', 'Patrick Hand', cursive;
    font-size: 40px;
    font-weight: 700;
    color: #6D28D9;
    transform: rotate(-1deg);
  }}
  .footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 18px;
    border-top: 2.5px dashed #A1A1AA;
    font-family: 'JetBrains Mono', monospace;
    font-size: 18px;
    font-weight: 800;
    color: #18181B;
  }}
"""


def _build_carousel_slide_html(packet: dict[str, Any], idx: int) -> str:
    font_css, logo_data = _embedded_assets()
    slides = packet["slides"]
    total = len(slides)
    s = slides[idx]
    layout = s.get("layout", "step_card")
    headline = html.escape(str(s.get("headline", "")))
    body = html.escape(str(s.get("body", "")))
    category = html.escape(str(packet.get("category", "Ostrune Insights")))
    audience = html.escape(str(packet.get("target_audience", "Tamil Founders")))

    logo_img = (
        f'<img src="{logo_data}" style="width:42px;height:42px;border-radius:10px;border:2px solid #2A2A2A;" />'
        if logo_data
        else '<div style="width:42px;height:42px;border-radius:10px;background:#9B59B6;"></div>'
    )

    dots = "".join(
        f'<span style="width:{"34px" if i == idx else "11px"};height:10px;border-radius:99px;background:{"#9B59B6" if i == idx else "#D6D2CA"};display:inline-block;"></span>'
        for i in range(total)
    )

    if idx == 0 or layout == "cover_hook":
        center_block = f"""
        <div class="eyebrow">{category}</div>
        <div class="headline" style="font-size:56px;">{headline}</div>
        <svg width="280" height="16" viewBox="0 0 280 16" fill="none">
          <path d="M4 11 Q140 3 276 10" stroke="#9B59B6" stroke-width="5" stroke-linecap="round"/>
        </svg>
        <div class="body-txt">{body}</div>
        <div style="padding:22px 26px;border-radius:14px;border:2.5px solid #2A2A2A;background:#F3EAF8;box-shadow:6px 6px 0px #9B59B6;display:flex;justify-content:space-between;align-items:center;">
          <span style="font-weight:800;font-size:22px;">For {audience}</span>
          <span class="hand-note" style="font-size:32px;">Swipe to learn -></span>
        </div>"""
    elif idx == total - 1 or layout == "cta_closer":
        center_block = f"""
        <div class="eyebrow" style="border-color:#2A2A2A;color:#2A2A2A;">TAKEAWAY & NEXT STEP</div>
        <div class="headline">{headline}</div>
        <div class="body-txt">{body}</div>
        <div style="padding:28px 30px;border-radius:14px;border:2.5px solid #2A2A2A;background:#9B59B6;color:#FFFFFF;box-shadow:7px 7px 0px #2A2A2A;">
          <div style="font-family:'JetBrains Mono',monospace;font-size:15px;font-weight:800;opacity:0.9;">FREE WEBSITE & SEO AUDIT</div>
          <div style="font-size:30px;font-weight:800;margin-top:8px;">Save this post & DM "AUDIT"</div>
          <div style="font-size:20px;margin-top:6px;opacity:0.95;">or visit ostrune.netlify.app</div>
        </div>"""
    elif layout == "problem_card":
        center_block = f"""
        <div class="eyebrow" style="border-color:#E74C3C;color:#E74C3C;background:#FEF6F5;">0{idx + 1} / THE BOTTLENECK</div>
        <div class="headline">{headline}</div>
        <div style="padding:28px 30px;border-radius:14px;border:2.5px solid #2A2A2A;background:#FEF6F5;box-shadow:6px 6px 0px #FADBD8;">
          <div class="body-txt" style="color:#2A2A2A;font-weight:600;">{body}</div>
        </div>
        <div class="hand-note" style="color:#E74C3C;">Fix this bottleneck before scaling ad spend</div>"""
    elif layout == "before_after":
        center_block = f"""
        <div class="eyebrow">0{idx + 1} / BEFORE vs AFTER</div>
        <div class="headline">{headline}</div>
        <div class="pt-card" style="background:#FEF6F5;border-color:#E74C3C;">
          <span style="color:#E74C3C;font-weight:900;">✕</span>
          <span>Heavy templates + cluttered mobile screen</span>
        </div>
        <div class="pt-card" style="background:#F1FBF8;border-color:#1ABC9C;">
          <span style="color:#1ABC9C;font-weight:900;">✓</span>
          <span>{body}</span>
        </div>"""
    else:
        center_block = f"""
        <div class="eyebrow">0{idx + 1} / ACTIONABLE STEP</div>
        <div class="headline">{headline}</div>
        <div class="pt-card" style="border-left:8px solid #9B59B6;padding:28px;">
          <span style="font-size:25px;font-weight:600;line-height:1.42;">{body}</span>
        </div>
        <div class="hand-note">Simple change, immediate clarity</div>"""

    right_footer = "Swipe -> | @ostrune" if idx == 0 else "ostrune.netlify.app"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8" /><style>{_base_card_css(font_css)}</style></head>
<body>
  <div class="canvas"><div class="dots"></div>
    <div class="frame">
      <div class="topbar">
        <div class="brand">{logo_img}<div><div class="brand-name">Ostrune</div><div class="brand-sub">{category}</div></div></div>
        <div class="pill">0{idx + 1} / 0{total}</div>
      </div>
      <div class="content">{center_block}</div>
      <div class="footer"><div style="display:flex;gap:8px;align-items:center;">{dots}</div><span>{right_footer}</span></div>
    </div>
  </div>
</body></html>"""


def _build_single_image_html(packet: dict[str, Any]) -> str:
    font_css, logo_data = _embedded_assets()
    card = packet["single_card"]
    eyebrow = html.escape(str(card.get("eyebrow", "OSTRUNE INSIGHT")))
    headline = html.escape(str(card.get("headline", "")))
    subhead = html.escape(str(card.get("subhead", "")))
    footer_cta = html.escape(str(card.get("footer_cta", "ostrune.netlify.app")))
    category = html.escape(str(packet.get("category", "Digital Agency")))

    logo_img = (
        f'<img src="{logo_data}" style="width:42px;height:42px;border-radius:10px;border:2px solid #2A2A2A;" />'
        if logo_data
        else '<div style="width:42px;height:42px;border-radius:10px;background:#9B59B6;"></div>'
    )

    pts_html = "".join(
        f"""
        <div class="pt-card">
          <span style="width:36px;height:36px;border-radius:9px;background:#9B59B6;color:#FFFFFF;border:2px solid #2A2A2A;display:flex;align-items:center;justify-content:center;font-weight:800;flex-shrink:0;">{i+1}</span>
          <span>{html.escape(str(p))}</span>
        </div>"""
        for i, p in enumerate((card.get("points") or [])[:4])
    )

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8" /><style>{_base_card_css(font_css)}</style></head>
<body>
  <div class="canvas"><div class="dots"></div>
    <div class="frame">
      <div class="topbar">
        <div class="brand">{logo_img}<div><div class="brand-name">Ostrune</div><div class="brand-sub">{category}</div></div></div>
        <div class="pill">OSTRUNE</div>
      </div>
      <div class="content">
        <div class="eyebrow">{eyebrow}</div>
        <div class="headline" style="font-size:46px;">{headline}</div>
        <div class="body-txt" style="font-size:24px;">{subhead}</div>
        <div style="display:flex;flex-direction:column;gap:14px;">{pts_html}</div>
      </div>
      <div class="footer"><span>{footer_cta}</span><span>DM "AUDIT"</span></div>
    </div>
  </div>
</body></html>"""


def render_carousel(packet: dict[str, Any], out_dir: str) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    paths: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for idx in range(len(packet["slides"])):
            html_str = _build_carousel_slide_html(packet, idx)
            page.set_content(html_str, wait_until="load")
            out_path = os.path.join(out_dir, f"slide_{idx + 1}.png")
            page.screenshot(path=out_path)
            paths.append(out_path)
        browser.close()
    print(f"[CAROUSEL RENDERED] {len(paths)} slides in {out_dir}")
    return paths


def render_single_image(packet: dict[str, Any], out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "post.png")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        page.set_content(_build_single_image_html(packet), wait_until="load")
        page.screenshot(path=out_path)
        browser.close()
    print(f"[SINGLE IMAGE RENDERED] {out_path}")
    return out_path
