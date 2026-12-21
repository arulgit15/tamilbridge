"""
Ostrune 9:16 Vertical Reel Motion Engine (1080x1920).
High-contrast mobile-first typography (#6D28D9 royal purple, #18181B deep charcoal,
#DC2626 crimson, #059669 emerald) implementing all 3 custom Ostrune Reel skills via
deterministic DirectorTimeline.setTime(t):
  - "teardown"   (ostrune-website-teardown-reel)
  - "ai_search"  (ostrune-ai-search-seo-reel)
  - "whiteboard" (ostrune-founder-whiteboard-reel)
"""

import base64
from functools import lru_cache
import html
import json
import os
import subprocess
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


def _build_reel_html(packet: dict[str, Any], beat_timings: list[dict], total_dur: float) -> str:
    font_css, logo_data = _embedded_assets()
    style = packet.get("reel_style", "teardown")
    category = html.escape(str(packet.get("category", "Ostrune Digital")))
    audience = html.escape(str(packet.get("target_audience", "Tamil Founders")))
    timings_json = json.dumps(beat_timings, ensure_ascii=False)

    logo_img = (
        f'<img src="{logo_data}" style="width:44px;height:44px;border-radius:10px;object-fit:contain;" />'
        if logo_data
        else '<div style="width:44px;height:44px;border-radius:10px;background:#6D28D9;"></div>'
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  {font_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: #FAF8F4;
    color: #18181B;
    font-family: 'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1920px;
    background:
      radial-gradient(ellipse 68% 42% at 15% 12%, rgba(109, 40, 217, 0.14) 0%, transparent 70%),
      radial-gradient(ellipse 58% 40% at 88% 82%, rgba(124, 58, 237, 0.12) 0%, transparent 70%),
      #FAF8F4;
  }}
  .grid-bg {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(109, 40, 217, 0.055) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(109, 40, 217, 0.055) 1px, transparent 1px),
      radial-gradient(rgba(55, 65, 81, 0.24) 1.4px, transparent 1.4px);
    background-size: 108px 108px, 108px 108px, 24px 24px;
  }}
  .topbar {{
    position: absolute;
    top: 145px;
    left: 56px;
    right: 82px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 10;
  }}
  .brand-pill {{
    display: flex;
    align-items: center;
    gap: 14px;
    background: #FFFFFF;
    border: 3px solid #18181B;
    border-radius: 16px;
    padding: 11px 20px;
    box-shadow: 5px 5px 0px #6D28D9;
  }}
  .brand-title {{ font-size: 27px; font-weight: 800; color: #18181B; line-height: 1.1; }}
  .brand-sub {{ font-family: 'JetBrains Mono', monospace; font-size: 15px; font-weight: 800; color: #374151; text-transform: uppercase; }}
  .beat-pill {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 19px;
    font-weight: 800;
    padding: 12px 22px;
    border-radius: 14px;
    border: 3px solid #18181B;
    background: #6D28D9;
    color: #FFFFFF;
    box-shadow: 5px 5px 0px #18181B;
    text-transform: uppercase;
  }}
  .progress-wrap {{
    position: absolute;
    top: 232px;
    left: 56px;
    right: 82px;
    height: 10px;
    border-radius: 99px;
    background: #E4E4E7;
    border: 2px solid #18181B;
    overflow: hidden;
    z-index: 10;
  }}
  .progress-fill {{
    height: 100%;
    width: 0%;
    background: #6D28D9;
  }}

  .stage-card {{
    position: absolute;
    top: 264px;
    left: 56px;
    right: 82px;
    height: 1040px;
    background: #FFFFFF;
    border: 3px solid #18181B;
    border-radius: 22px;
    box-shadow: 10px 10px 0px #D4D4D8;
    padding: 40px 44px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
    z-index: 5;
  }}
  .stage-meta {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }}
  .cat-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 17px;
    font-weight: 800;
    color: #5B21B6;
    background: #EDE9FE;
    border: 2px solid #7C3AED;
    padding: 8px 16px;
    border-radius: 10px;
    text-transform: uppercase;
  }}
  .aud-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 800;
    color: #18181B;
    background: #F4F4F5;
    border: 2px solid #D4D4D8;
    padding: 8px 14px;
    border-radius: 99px;
  }}
  .headline-wrap {{
    margin: 10px 0 4px;
  }}
  .on-screen-title {{
    font-size: 60px;
    font-weight: 800;
    line-height: 1.13;
    letter-spacing: -1.2px;
    color: #18181B;
  }}
  .title-bar {{
    height: 8px;
    width: 0px;
    margin-top: 14px;
    background: #6D28D9;
    border-radius: 99px;
  }}
  .visual-box {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 24px;
    padding: 14px 0;
  }}
  .stage-footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 16px;
    border-top: 2.5px dashed #A1A1AA;
    font-family: 'JetBrains Mono', monospace;
    font-size: 21px;
    font-weight: 800;
    color: #18181B;
  }}

  /* Subtitle Safe Zone y: 1330..1535 */
  .subtitle-box {{
    position: absolute;
    top: 1330px;
    left: 56px;
    right: 82px;
    min-height: 155px;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 15;
  }}
  .subtitle-pill {{
    background: #18181B;
    color: #FFFFFF;
    border: 3px solid #7C3AED;
    box-shadow: 7px 7px 0px #6D28D9;
    border-radius: 18px;
    padding: 22px 30px;
    font-size: 35px;
    font-weight: 800;
    line-height: 1.32;
    text-align: center;
  }}

  /* High-contrast, phone-sized visual widgets */
  .phone-frame {{
    width: 520px;
    margin: 0 auto;
    border: 4px solid #18181B;
    border-radius: 32px;
    background: #F4F4F5;
    padding: 26px;
    box-shadow: 9px 9px 0px #D4D4D8;
  }}
  .phone-bar {{
    height: 14px;
    width: 110px;
    border-radius: 99px;
    background: #A1A1AA;
    margin: 0 auto 20px;
  }}
  .timer-readout {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 88px;
    font-weight: 800;
    color: #DC2626;
    text-align: center;
    font-variant-numeric: tabular-nums;
    margin: 6px 0 14px;
  }}
  .meter-track {{
    width: 100%;
    height: 36px;
    border: 3px solid #18181B;
    border-radius: 12px;
    background: #FFFFFF;
    padding: 4px;
    overflow: hidden;
  }}
  .meter-fill {{
    height: 100%;
    border-radius: 6px;
    background: #DC2626;
  }}
  .card-row {{
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 24px 26px;
    border-radius: 16px;
    border: 3px solid #18181B;
    background: #FAF8F4;
    box-shadow: 6px 6px 0px #D4D4D8;
    font-size: 29px;
    font-weight: 800;
    color: #18181B;
    line-height: 1.28;
  }}
  .num-chip {{
    min-width: 54px;
    height: 50px;
    padding: 0 12px;
    border-radius: 12px;
    border: 2.5px solid #18181B;
    background: #6D28D9;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 22px;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .hand-note {{
    font-family: 'Caveat', 'Patrick Hand', cursive;
    font-size: 44px;
    font-weight: 700;
    color: #6D28D9;
    transform: rotate(-1deg);
    text-align: center;
    line-height: 1.15;
  }}
  .search-bar {{
    border: 3px solid #18181B;
    border-radius: 16px;
    background: #FFFFFF;
    box-shadow: 6px 6px 0px #D4D4D8;
    padding: 24px 26px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px;
    font-weight: 800;
    color: #18181B;
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  .sticky-box {{
    position: relative;
    padding: 40px 38px;
    border: 3.5px solid #18181B;
    border-radius: 18px;
    background: #FEF9C3;
    box-shadow: 9px 9px 0px #D97706;
    transform: rotate(-0.8deg);
  }}
  .tape {{
    position: absolute;
    top: -16px;
    left: 50%;
    transform: translateX(-50%);
    width: 170px;
    height: 30px;
    background: rgba(217, 119, 6, 0.35);
    border: 2px dashed rgba(24, 24, 27, 0.55);
    border-radius: 4px;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="grid-bg"></div>

    <div class="topbar">
      <div class="brand-pill">
        {logo_img}
        <div>
          <div class="brand-title">Ostrune Digital</div>
          <div class="brand-sub">Web • App • SEO / AEO / GEO</div>
        </div>
      </div>
      <div class="beat-pill" id="metric-badge">HOOK</div>
    </div>

    <div class="progress-wrap"><div class="progress-fill" id="global-progress"></div></div>

    <div class="stage-card">
      <div class="stage-meta">
        <span class="cat-tag">{category}</span>
        <span class="aud-tag">{audience}</span>
      </div>

      <div class="headline-wrap">
        <div class="on-screen-title" id="beat-title"></div>
        <div class="title-bar" id="title-bar"></div>
      </div>

      <div class="visual-box" id="visual-stage"></div>

      <div class="stage-footer">
        <span id="beat-counter">01 / 04</span>
        <span>ostrune.netlify.app</span>
      </div>
    </div>

    <div class="subtitle-box">
      <div class="subtitle-pill" id="sub-text"></div>
    </div>
  </div>

<script>
const BEATS = {timings_json};
const TOTAL_DUR = {total_dur};
const STYLE = {json.dumps(style)};

function escapeHtml(s) {{
  return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}}

function renderVisual(beatIdx, p) {{
  const stage = document.getElementById("visual-stage");
  const slideOpacity = Math.min(1, 0.45 + p * 3.5);

  if (STYLE === "teardown") {{
    if (beatIdx === 0) {{
      const rot = Math.round(p * 720);
      stage.innerHTML = `
        <div class="phone-frame" style="opacity:${{slideOpacity}};">
          <div class="phone-bar"></div>
          <div style="background:#FFFFFF;border:3px solid #18181B;border-radius:18px;padding:42px 28px;text-align:center;">
            <svg width="88" height="88" viewBox="0 0 64 64" style="transform:rotate(${{rot}}deg);margin-bottom:18px;">
              <circle cx="32" cy="32" r="24" stroke="#E4E4E7" stroke-width="7" fill="none"/>
              <path d="M32 8 A24 24 0 0 1 56 32" stroke="#6D28D9" stroke-width="7" stroke-linecap="round" fill="none"/>
            </svg>
            <div style="font-size:32px;font-weight:800;color:#18181B;">Loading on 4G...</div>
            <div style="font-size:24px;color:#DC2626;margin-top:10px;font-weight:800;">Paid Click Waiting</div>
          </div>
        </div>
        <div class="hand-note">Paid click wasted before screen opens</div>`;
      return;
    }}
    if (beatIdx === 1) {{
      const secs = (Math.min(1, p * 1.25) * 4.2).toFixed(1);
      const pct = Math.min(92, Math.max(12, Math.round(p * 105)));
      stage.innerHTML = `
        <div style="border:3px solid #18181B;border-radius:20px;background:#FEF2F2;padding:34px;box-shadow:8px 8px 0px #FCA5A5;">
          <div style="font-family:'JetBrains Mono',monospace;font-size:20px;font-weight:800;color:#B91C1C;">4G MOBILE LOAD WATERFALL</div>
          <div class="timer-readout">${{secs}}s</div>
          <div class="meter-track"><div class="meter-fill" style="width:${{pct}}%;"></div></div>
          <div style="margin-top:20px;font-size:27px;font-weight:800;color:#18181B;text-align:center;line-height:1.3;">Heavy images + unused scripts block the Buy button</div>
        </div>
        <div class="hand-note" style="color:#DC2626;">Every extra second loses warm buyers</div>`;
      return;
    }}
    if (beatIdx === 2) {{
      const c1 = p > 0.02;
      const c2 = p > 0.28;
      const c3 = p > 0.54;
      stage.innerHTML = `
        <div class="card-row" style="opacity:${{c1 ? 1 : 0.65}};border-color:${{c1 ? "#6D28D9" : "#18181B"}};background:${{c1 ? "#F5F3FF" : "#FAF8F4"}};"><span class="num-chip">01</span><span>Compress giant hero PNGs to WebP</span></div>
        <div class="card-row" style="opacity:${{c2 ? 1 : 0.65}};border-color:${{c2 ? "#6D28D9" : "#18181B"}};background:${{c2 ? "#F5F3FF" : "#FAF8F4"}};"><span class="num-chip">02</span><span>Defer blocking tracking scripts</span></div>
        <div class="card-row" style="opacity:${{c3 ? 1 : 0.65}};border-color:${{c3 ? "#6D28D9" : "#18181B"}};background:${{c3 ? "#F5F3FF" : "#FAF8F4"}};"><span class="num-chip">03</span><span>Show clear offer + CTA on screen 1</span></div>
        <div class="hand-note" style="color:#059669;">Target: Under 1.0s clean mobile load</div>`;
      return;
    }}
  }} else if (STYLE === "ai_search") {{
    if (beatIdx === 0) {{
      const query = "Best web & SEO studio near me...";
      const chars = Math.max(5, Math.floor(query.length * Math.min(1, p * 1.4)));
      stage.innerHTML = `
        <div class="search-bar">
          <span style="color:#6D28D9;font-size:34px;font-weight:900;">Q</span>
          <span>${{escapeHtml(query.slice(0, chars))}}|</span>
        </div>
        <div style="border:3px solid #18181B;border-radius:18px;background:#EDE9FE;padding:34px;box-shadow:7px 7px 0px #6D28D9;">
          <div style="font-family:'JetBrains Mono',monospace;font-size:19px;font-weight:800;color:#5B21B6;">GOOGLE AI + CHATGPT DISCOVERY</div>
          <div style="font-size:31px;font-weight:800;margin-top:12px;color:#18181B;line-height:1.28;">Buyers ask AI before clicking 10 links.</div>
        </div>
        <div class="hand-note">SEO alone isn't enough in 2026</div>`;
      return;
    }}
    if (beatIdx === 1) {{
      const c2 = p > 0.30;
      stage.innerHTML = `
        <div class="card-row" style="background:#FEF2F2;border-color:#DC2626;">
          <span style="color:#DC2626;font-weight:900;font-size:32px;">✕</span>
          <span>Vague slogans & keyword stuffing -> Skipped by AI</span>
        </div>
        <div class="card-row" style="background:#ECFDF5;border-color:#059669;opacity:${{c2 ? 1 : 0.65}};">
          <span style="color:#059669;font-weight:900;font-size:32px;">✓</span>
          <span>Direct Q&A answers + real proof -> Cited cleanly</span>
        </div>
        <div class="hand-note" style="color:#DC2626;">Clarity beats long fluff</div>`;
      return;
    }}
    if (beatIdx === 2) {{
      const c1 = p > 0.02;
      const c2 = p > 0.28;
      const c3 = p > 0.54;
      stage.innerHTML = `
        <div class="card-row" style="opacity:${{c1 ? 1 : 0.65}};background:${{c1 ? "#F5F3FF" : "#FAF8F4"}};"><span class="num-chip">SEO</span><span>Clean headings + local Google profile</span></div>
        <div class="card-row" style="opacity:${{c2 ? 1 : 0.65}};background:${{c2 ? "#F5F3FF" : "#FAF8F4"}};"><span class="num-chip">AEO</span><span>40-word answer-first FAQ blocks</span></div>
        <div class="card-row" style="opacity:${{c3 ? 1 : 0.65}};background:${{c3 ? "#F5F3FF" : "#FAF8F4"}};"><span class="num-chip">GEO</span><span>Schema markup + llms.txt trust facts</span></div>`;
      return;
    }}
  }} else {{
    const drawOff = Math.round(320 * (1 - Math.min(1, p * 1.6)));
    if (beatIdx === 0) {{
      stage.innerHTML = `
        <div class="sticky-box">
          <div class="tape"></div>
          <div style="font-family:'Caveat',cursive;font-size:52px;font-weight:700;line-height:1.15;color:#18181B;">
            "${{escapeHtml(BEATS[0].subtitle_tanglish)}}"
          </div>
        </div>
        <svg width="360" height="24" viewBox="0 0 360 24" style="margin:0 auto;">
          <path d="M8 14 Q180 4 352 14" stroke="#6D28D9" stroke-width="7" stroke-linecap="round" fill="none" stroke-dasharray="340" stroke-dashoffset="${{drawOff}}"/>
        </svg>
        <div class="hand-note">Quick reality check for founders</div>`;
      return;
    }}
    if (beatIdx === 1) {{
      const c2 = p > 0.30;
      stage.innerHTML = `
        <div class="card-row" style="background:#FEF2F2;border-color:#DC2626;">
          <span style="color:#DC2626;font-weight:900;font-size:32px;">✕</span>
          <span>No domain ownership or slow template code</span>
        </div>
        <div class="card-row" style="background:#FEF2F2;border-color:#DC2626;opacity:${{c2 ? 1 : 0.65}};">
          <span style="color:#DC2626;font-weight:900;font-size:32px;">✕</span>
          <span>Zero analytics or search visibility setup</span>
        </div>
        <div class="hand-note" style="color:#DC2626;">Cheap upfront often costs 2x to rebuild</div>`;
      return;
    }}
    if (beatIdx === 2) {{
      const c1 = p > 0.02;
      const c2 = p > 0.28;
      const c3 = p > 0.54;
      stage.innerHTML = `
        <div class="card-row" style="background:#ECFDF5;border-color:#059669;opacity:${{c1 ? 1 : 0.65}};"><span class="num-chip" style="background:#059669;">✓</span><span>Verify domain & source access upfront</span></div>
        <div class="card-row" style="background:#ECFDF5;border-color:#059669;opacity:${{c2 ? 1 : 0.65}};"><span class="num-chip" style="background:#059669;">✓</span><span>Demand clean 4G mobile load speed</span></div>
        <div class="card-row" style="background:#ECFDF5;border-color:#059669;opacity:${{c3 ? 1 : 0.65}};"><span class="num-chip" style="background:#059669;">✓</span><span>Build SEO + AEO + GEO from day one</span></div>`;
      return;
    }}
  }}

  /* Shared Beat 3 (index 3) CTA Lockup — cursor points cleanly at bottom-right corner */
  const curRight = Math.round(48 - Math.min(1, p * 1.4) * 56);
  const curBot = Math.round(-28 + Math.min(1, p * 1.4) * 18);
  stage.innerHTML = `
    <div style="border:3px solid #18181B;border-radius:20px;background:#EDE9FE;padding:44px 36px;box-shadow:9px 9px 0px #6D28D9;text-align:center;">
      <div style="font-family:'JetBrains Mono',monospace;font-size:21px;font-weight:800;color:#5B21B6;">NEXT STEP</div>
      <div style="font-size:44px;font-weight:800;margin:14px 0 22px;color:#18181B;line-height:1.18;">Free Website & SEO Review</div>
      <div style="position:relative;display:inline-block;padding:20px 38px;background:#6D28D9;color:#FFFFFF;border:3px solid #18181B;border-radius:14px;font-size:28px;font-weight:800;box-shadow:4px 4px 0px #18181B;">
        DM "AUDIT" or Link in Bio
        <svg width="40" height="40" viewBox="0 0 24 24" style="position:absolute;right:${{curRight}}px;bottom:${{curBot}}px;">
          <path d="M4 2 L20 11 L12 13 L10 21 Z" fill="#FFFFFF" stroke="#18181B" stroke-width="2.2"/>
        </svg>
      </div>
    </div>
    <div class="hand-note">Save this Reel & share with a Tamil business owner</div>`;
}}

window.DirectorTimeline = {{
  setTime(t) {{
    let activeIdx = BEATS.length - 1;
    for (let i = 0; i < BEATS.length; i++) {{
      if (t >= BEATS[i].start && t <= BEATS[i].end) {{
        activeIdx = i;
        break;
      }}
    }}
    const b = BEATS[activeIdx];
    const p = Math.max(0, Math.min(1, (t - b.start) / Math.max(0.1, b.duration)));
    document.getElementById("global-progress").style.width = `${{Math.min(100, (t / TOTAL_DUR) * 100).toFixed(1)}}%`;
    document.getElementById("beat-title").textContent = b.on_screen_text;
    document.getElementById("title-bar").style.width = `${{Math.min(260, Math.max(60, Math.round(p * 320)))}}px`;
    document.getElementById("sub-text").textContent = b.subtitle_tanglish;
    document.getElementById("metric-badge").textContent = b.metric_badge || b.label;
    document.getElementById("beat-counter").textContent = `0${{activeIdx + 1}} / 0${{BEATS.length}}`;
    renderVisual(activeIdx, p);
  }}
}};

window.DirectorTimeline.setTime(0);
</script>
</body>
</html>"""


def render_reel_video(
    packet: dict[str, Any],
    audio_path: str,
    beat_timings: list[dict],
    out_dir: str,
    fps: int = 20,
) -> tuple[str, str]:
    """
    Renders 1080x1920 Reel via Playwright DirectorTimeline -> FFmpeg MP4 + audio track.
    Also saves a cover/preview frame (reel_cover.png) for quick visual QA.
    """
    os.makedirs(out_dir, exist_ok=True)
    total_dur = max(2.5, beat_timings[-1]["end"])
    html_str = _build_reel_html(packet, beat_timings, total_dur)
    html_path = os.path.join(out_dir, "reel_scene.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_str)

    mp4_path = os.path.join(out_dir, "reel.mp4")
    cover_path = os.path.join(out_dir, "reel_cover.png")
    total_frames = max(1, int(round(total_dur * fps)))

    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-nostats",
        "-loglevel",
        "error",
        "-f",
        "image2pipe",
        "-vcodec",
        "mjpeg",
        "-framerate",
        str(fps),
        "-i",
        "-",
        "-i",
        audio_path,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        mp4_path,
    ]
    ffmpeg_log = os.path.join(out_dir, "ffmpeg.log")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.set_content(html_str, wait_until="load")

        page.evaluate("window.DirectorTimeline.setTime(0.9)")
        page.screenshot(path=cover_path)

        with open(ffmpeg_log, "wb") as log_fh:
            proc = subprocess.Popen(
                ffmpeg_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=log_fh,
            )
            assert proc.stdin is not None
            try:
                for f_idx in range(total_frames):
                    t = f_idx / fps
                    page.evaluate(f"window.DirectorTimeline.setTime({t:.4f})")
                    frame_bytes = page.screenshot(type="jpeg", quality=90)
                    proc.stdin.write(frame_bytes)
            finally:
                proc.stdin.close()
            ret = proc.wait()
        browser.close()
        if ret != 0:
            err_txt = open(ffmpeg_log, "r", encoding="utf-8", errors="ignore").read() if os.path.exists(ffmpeg_log) else ""
            raise RuntimeError(f"FFmpeg reel mux failed (code {ret}): {err_txt[-400:]}")

    print(f"[REEL RENDERED] {mp4_path} ({total_frames} frames @ {fps}fps, {total_dur:.2f}s)")
    return mp4_path, cover_path
