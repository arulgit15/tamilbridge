"""
Ostrune 9:16 Vertical Reel Motion Engine (1080x1920).
Implements all 3 custom Ostrune Reel skills via deterministic DirectorTimeline.setTime(t):
  - "teardown"   (ostrune-website-teardown-reel)
  - "ai_search"  (ostrune-ai-search-seo-reel)
  - "whiteboard" (ostrune-founder-whiteboard-reel)
Captures headless Chromium frames and pipes directly into FFmpeg MP4 muxing with -14 LUFS audio.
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
    audience = html.escape(str(packet.get("target_audience", "Tamil Business Owners")))
    timings_json = json.dumps(beat_timings, ensure_ascii=False)

    logo_img = (
        f'<img src="{logo_data}" style="width:38px;height:38px;border-radius:8px;object-fit:contain;" />'
        if logo_data
        else '<div style="width:38px;height:38px;border-radius:8px;background:#9B59B6;"></div>'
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
    color: #2A2A2A;
    font-family: 'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1920px;
    background:
      radial-gradient(ellipse 68% 42% at 15% 12%, rgba(155, 89, 182, 0.14) 0%, transparent 70%),
      radial-gradient(ellipse 58% 40% at 88% 82%, rgba(155, 89, 182, 0.10) 0%, transparent 70%),
      #FAF8F4;
  }}
  .grid-bg {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(155, 89, 182, 0.05) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(155, 89, 182, 0.05) 1px, transparent 1px),
      radial-gradient(rgba(107, 114, 128, 0.24) 1.3px, transparent 1.3px);
    background-size: 108px 108px, 108px 108px, 24px 24px;
  }}
  /* Top IG Safe Zone ends ~150px */
  .topbar {{
    position: absolute;
    top: 155px;
    left: 60px;
    right: 85px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 10;
  }}
  .brand-pill {{
    display: flex;
    align-items: center;
    gap: 12px;
    background: #FFFFFF;
    border: 2.5px solid #2A2A2A;
    border-radius: 14px;
    padding: 10px 18px;
    box-shadow: 4px 4px 0px #9B59B6;
  }}
  .brand-title {{ font-size: 23px; font-weight: 800; color: #2A2A2A; line-height: 1.1; }}
  .brand-sub {{ font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 700; color: #6B7280; text-transform: uppercase; }}
  .beat-pill {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 800;
    padding: 10px 18px;
    border-radius: 12px;
    border: 2.5px solid #2A2A2A;
    background: #9B59B6;
    color: #FFFFFF;
    box-shadow: 4px 4px 0px #2A2A2A;
    text-transform: uppercase;
  }}
  .progress-wrap {{
    position: absolute;
    top: 232px;
    left: 60px;
    right: 85px;
    height: 8px;
    border-radius: 99px;
    background: #E5E7EB;
    border: 1.5px solid #2A2A2A;
    overflow: hidden;
    z-index: 10;
  }}
  .progress-fill {{
    height: 100%;
    width: 0%;
    background: #9B59B6;
  }}

  /* Main Visual Stage strictly inside safe bounds y: 265..1310, right margin 115px */
  .stage-card {{
    position: absolute;
    top: 265px;
    left: 60px;
    right: 85px;
    height: 1035px;
    background: #FFFFFF;
    border: 3px solid #2A2A2A;
    border-radius: 22px;
    box-shadow: 10px 10px 0px #D6D2CA;
    padding: 44px 44px;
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
  }}
  .cat-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 800;
    color: #9B59B6;
    background: #F3EAF8;
    border: 2px dashed #9B59B6;
    padding: 7px 14px;
    border-radius: 8px;
    text-transform: uppercase;
  }}
  .aud-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    color: #4B5563;
    background: #F3F4F6;
    padding: 7px 12px;
    border-radius: 99px;
  }}
  .headline-wrap {{
    position: relative;
    margin: 12px 0;
  }}
  .on-screen-title {{
    position: relative;
    z-index: 2;
    font-size: 56px;
    font-weight: 800;
    line-height: 1.14;
    letter-spacing: -1.2px;
    color: #2A2A2A;
  }}
  .hl-wipe {{
    position: absolute;
    left: -6px;
    bottom: 2px;
    height: 22px;
    width: 0%;
    background: rgba(155, 89, 182, 0.24);
    border-radius: 6px;
    z-index: 1;
  }}
  .visual-box {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 22px;
    padding: 18px 0;
  }}
  .stage-footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 16px;
    border-top: 2px dashed #D6D2CA;
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    font-weight: 700;
    color: #6B7280;
  }}

  /* Subtitle Safe Zone y: 1335..1540 */
  .subtitle-box {{
    position: absolute;
    top: 1335px;
    left: 60px;
    right: 85px;
    min-height: 145px;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 15;
  }}
  .subtitle-pill {{
    background: #2A2A2A;
    color: #FFFFFF;
    border: 2.5px solid #9B59B6;
    box-shadow: 6px 6px 0px #9B59B6;
    border-radius: 16px;
    padding: 20px 28px;
    font-size: 32px;
    font-weight: 700;
    line-height: 1.32;
    text-align: center;
  }}

  /* Skill-specific widgets */
  .phone-frame {{
    width: 390px;
    margin: 0 auto;
    border: 3.5px solid #2A2A2A;
    border-radius: 30px;
    background: #FAF8F4;
    padding: 22px;
    box-shadow: 8px 8px 0px #E5E1D8;
  }}
  .phone-bar {{
    height: 12px;
    width: 90px;
    border-radius: 99px;
    background: #D1D5DB;
    margin: 0 auto 18px;
  }}
  .timer-readout {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 74px;
    font-weight: 800;
    color: #E74C3C;
    text-align: center;
    font-variant-numeric: tabular-nums;
  }}
  .meter-track {{
    width: 100%;
    height: 30px;
    border: 2.5px solid #2A2A2A;
    border-radius: 10px;
    background: #FFFFFF;
    padding: 3px;
    overflow: hidden;
  }}
  .meter-fill {{
    height: 100%;
    border-radius: 5px;
    background: #E74C3C;
  }}
  .card-row {{
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px 24px;
    border-radius: 14px;
    border: 2.5px solid #2A2A2A;
    background: #FAF8F4;
    box-shadow: 5px 5px 0px #E5E1D8;
    font-size: 25px;
    font-weight: 700;
  }}
  .num-chip {{
    width: 44px;
    height: 44px;
    border-radius: 10px;
    border: 2px solid #2A2A2A;
    background: #9B59B6;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 20px;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .hand-note {{
    font-family: 'Caveat', 'Patrick Hand', cursive;
    font-size: 38px;
    font-weight: 700;
    color: #9B59B6;
    transform: rotate(-1.2deg);
    text-align: center;
  }}
  .search-bar {{
    border: 2.5px solid #2A2A2A;
    border-radius: 14px;
    background: #FAF8F4;
    padding: 20px 24px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 24px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .sticky-box {{
    position: relative;
    padding: 36px 34px;
    border: 3px solid #2A2A2A;
    border-radius: 16px;
    background: #FEF9E7;
    box-shadow: 8px 8px 0px #F39C12;
    transform: rotate(-0.8deg);
  }}
  .tape {{
    position: absolute;
    top: -15px;
    left: 50%;
    transform: translateX(-50%);
    width: 150px;
    height: 28px;
    background: rgba(243, 156, 18, 0.36);
    border: 1.5px dashed rgba(42, 42, 42, 0.5);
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
        <div class="hl-wipe" id="hl-wipe"></div>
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
  const slideOpacity = Math.min(1, p * 4.5);

  if (STYLE === "teardown") {{
    if (beatIdx === 0) {{
      const rot = Math.round(p * 720);
      stage.innerHTML = `
        <div class="phone-frame" style="opacity:${{slideOpacity}};transform:translateY(${{(1-slideOpacity)*18}}px);">
          <div class="phone-bar"></div>
          <div style="background:#FFFFFF;border:2px solid #2A2A2A;border-radius:16px;padding:34px 24px;text-align:center;">
            <svg width="68" height="68" viewBox="0 0 64 64" style="transform:rotate(${{rot}}deg);margin-bottom:16px;">
              <circle cx="32" cy="32" r="24" stroke="#E5E7EB" stroke-width="7" fill="none"/>
              <path d="M32 8 A24 24 0 0 1 56 32" stroke="#9B59B6" stroke-width="7" stroke-linecap="round" fill="none"/>
            </svg>
            <div style="font-size:24px;font-weight:800;color:#2A2A2A;">Loading on 4G...</div>
            <div style="font-size:18px;color:#E74C3C;margin-top:8px;font-weight:700;">Ad Click Waiting</div>
          </div>
        </div>
        <div class="hand-note">Paid click wasted before screen opens</div>`;
      return;
    }}
    if (beatIdx === 1) {{
      const secs = (Math.min(1, p * 1.25) * 4.2).toFixed(1);
      const pct = Math.min(92, Math.round(p * 105));
      stage.innerHTML = `
        <div style="border:2.5px solid #2A2A2A;border-radius:18px;background:#FEF6F5;padding:30px;box-shadow:6px 6px 0px #FADBD8;">
          <div style="font-family:'JetBrains Mono',monospace;font-size:16px;font-weight:800;color:#E74C3C;">4G MOBILE LOAD WATERFALL</div>
          <div class="timer-readout">${{secs}}s</div>
          <div class="meter-track"><div class="meter-fill" style="width:${{pct}}%;"></div></div>
          <div style="margin-top:16px;font-size:22px;font-weight:700;color:#2A2A2A;text-align:center;">Heavy images + unused scripts block the Buy button</div>
        </div>
        <div class="hand-note" style="color:#E74C3C;">Every extra second loses warm buyers</div>`;
      return;
    }}
    if (beatIdx === 2) {{
      const s1 = p > 0.05 ? 1 : 0.2;
      const s2 = p > 0.30 ? 1 : 0.2;
      const s3 = p > 0.55 ? 1 : 0.2;
      stage.innerHTML = `
        <div class="card-row" style="opacity:${{s1}};"><span class="num-chip">01</span><span>Compress giant hero PNGs to WebP</span></div>
        <div class="card-row" style="opacity:${{s2}};"><span class="num-chip">02</span><span>Defer blocking tracking scripts</span></div>
        <div class="card-row" style="opacity:${{s3}};"><span class="num-chip">03</span><span>Show clear offer + CTA on screen 1</span></div>
        <div class="hand-note" style="color:#1ABC9C;">Target: Under 1.0s clean mobile load</div>`;
      return;
    }}
  }} else if (STYLE === "ai_search") {{
    if (beatIdx === 0) {{
      const query = "Best web & SEO studio near me...";
      const chars = Math.max(4, Math.floor(query.length * Math.min(1, p * 1.4)));
      stage.innerHTML = `
        <div class="search-bar">
          <span style="color:#9B59B6;font-size:28px;">Q</span>
          <span>${{escapeHtml(query.slice(0, chars))}}|</span>
        </div>
        <div style="border:2.5px solid #2A2A2A;border-radius:16px;background:#F3EAF8;padding:28px;opacity:${{slideOpacity}};">
          <div style="font-family:'JetBrains Mono',monospace;font-size:15px;font-weight:800;color:#9B59B6;">GOOGLE AI + CHATGPT DISCOVERY</div>
          <div style="font-size:26px;font-weight:800;margin-top:10px;">Buyers ask AI before clicking 10 links.</div>
        </div>
        <div class="hand-note">SEO alone isn't enough in 2026</div>`;
      return;
    }}
    if (beatIdx === 1) {{
      stage.innerHTML = `
        <div class="card-row" style="background:#FEF6F5;border-color:#E74C3C;opacity:${{slideOpacity}};">
          <span style="color:#E74C3C;font-weight:900;">✕</span>
          <span>Vague slogans & keyword stuffing -> Skipped by AI</span>
        </div>
        <div class="card-row" style="background:#F1FBF8;border-color:#1ABC9C;opacity:${{p > 0.35 ? 1 : 0.25}};">
          <span style="color:#1ABC9C;font-weight:900;">✓</span>
          <span>Direct Q&A answers + real proof -> Cited cleanly</span>
        </div>
        <div class="hand-note" style="color:#E74C3C;">Clarity beats long fluff</div>`;
      return;
    }}
    if (beatIdx === 2) {{
      const s1 = p > 0.05 ? 1 : 0.2;
      const s2 = p > 0.30 ? 1 : 0.2;
      const s3 = p > 0.55 ? 1 : 0.2;
      stage.innerHTML = `
        <div class="card-row" style="opacity:${{s1}};"><span class="num-chip">SEO</span><span>Clean headings + local Google profile</span></div>
        <div class="card-row" style="opacity:${{s2}};"><span class="num-chip">AEO</span><span>40-word answer-first FAQ blocks</span></div>
        <div class="card-row" style="opacity:${{s3}};"><span class="num-chip">GEO</span><span>Schema markup + llms.txt trust facts</span></div>`;
      return;
    }}
  }} else {{
    /* whiteboard */
    const drawOff = Math.round(320 * (1 - Math.min(1, p * 1.6)));
    if (beatIdx === 0) {{
      stage.innerHTML = `
        <div class="sticky-box" style="opacity:${{slideOpacity}};">
          <div class="tape"></div>
          <div style="font-family:'Caveat',cursive;font-size:46px;font-weight:700;line-height:1.15;">
            "${{escapeHtml(BEATS[0].subtitle_tanglish)}}"
          </div>
        </div>
        <svg width="340" height="24" viewBox="0 0 340 24" style="margin:0 auto;">
          <path d="M8 14 Q170 4 332 14" stroke="#9B59B6" stroke-width="6" stroke-linecap="round" fill="none" stroke-dasharray="320" stroke-dashoffset="${{drawOff}}"/>
        </svg>
        <div class="hand-note">Quick reality check for founders</div>`;
      return;
    }}
    if (beatIdx === 1) {{
      stage.innerHTML = `
        <div class="card-row" style="background:#FEF6F5;border-color:#E74C3C;">
          <span style="color:#E74C3C;font-weight:900;">✕</span>
          <span>No domain ownership or slow template code</span>
        </div>
        <div class="card-row" style="background:#FEF6F5;border-color:#E74C3C;opacity:${{p > 0.35 ? 1 : 0.25}};">
          <span style="color:#E74C3C;font-weight:900;">✕</span>
          <span>Zero analytics or search visibility setup</span>
        </div>
        <div class="hand-note" style="color:#E74C3C;">Cheap upfront often costs 2x to rebuild</div>`;
      return;
    }}
    if (beatIdx === 2) {{
      const s1 = p > 0.05 ? 1 : 0.2;
      const s2 = p > 0.30 ? 1 : 0.2;
      const s3 = p > 0.55 ? 1 : 0.2;
      stage.innerHTML = `
        <div class="card-row" style="background:#F1FBF8;opacity:${{s1}};"><span class="num-chip" style="background:#1ABC9C;">✓</span><span>Verify domain & source access upfront</span></div>
        <div class="card-row" style="background:#F1FBF8;opacity:${{s2}};"><span class="num-chip" style="background:#1ABC9C;">✓</span><span>Demand clean 4G mobile load speed</span></div>
        <div class="card-row" style="background:#F1FBF8;opacity:${{s3}};"><span class="num-chip" style="background:#1ABC9C;">✓</span><span>Build SEO + AEO + GEO from day one</span></div>`;
      return;
    }}
  }}

  /* Shared Beat 3 (index 3) CTA Lockup across all 3 skills */
  const curX = Math.round(70 + Math.min(1, p * 1.4) * 260);
  const curY = Math.round(140 - Math.min(1, p * 1.4) * 80);
  stage.innerHTML = `
    <div style="position:relative;border:3px solid #2A2A2A;border-radius:18px;background:#F3EAF8;padding:38px 34px;box-shadow:8px 8px 0px #9B59B6;text-align:center;">
      <div style="font-family:'JetBrains Mono',monospace;font-size:17px;font-weight:800;color:#9B59B6;">NEXT STEP</div>
      <div style="font-size:38px;font-weight:800;margin:14px 0;color:#2A2A2A;">Free Website & SEO Review</div>
      <div style="display:inline-block;margin-top:8px;padding:16px 32px;background:#9B59B6;color:#FFFFFF;border:2.5px solid #2A2A2A;border-radius:12px;font-size:24px;font-weight:800;">
        DM "AUDIT" or Link in Bio
      </div>
      <svg width="36" height="36" viewBox="0 0 24 24" style="position:absolute;left:${{curX}}px;bottom:${{curY}}px;">
        <path d="M4 2 L20 11 L12 13 L10 21 Z" fill="#FFFFFF" stroke="#2A2A2A" stroke-width="2"/>
      </svg>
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
    document.getElementById("hl-wipe").style.width = `${{Math.min(100, Math.round(p * 180))}}%`;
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
    Also saves a cover/preview frame (cover.png) for quick visual QA.
    Returns (mp4_path, cover_png_path).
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

        # Save beat 1 cover preview frame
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
