"""
Generate Printable Lead Magnet PDFs for TamilBridge using Playwright Chromium:
  1) web/public/downloads/tamilbridge-7-language-starter-guide.pdf
  2) web/public/downloads/tamilbridge-7-day-worksheets.pdf
"""

import html
import json
import os
from playwright.sync_api import sync_playwright

from video_renderer import FONT_STACK


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MASTER_30 = os.path.join(ROOT_DIR, "curriculum", "lessons_30_master.json")
OUT_DIR = os.path.join(ROOT_DIR, "web", "public", "downloads")


def build_starter_guide_pdf() -> str:
    with open(MASTER_30, "r", encoding="utf-8") as f:
        lessons = json.load(f)

    rows_html = ""
    for l in lessons:
        rows_html += f"""
        <tr>
          <td><b>{html.escape(l['lesson_id'])}</b></td>
          <td style="color:#C84B31;font-weight:700;font-size:15px;">{html.escape(l['tamil_phrase'])}</td>
          <td style="color:#146C78;font-weight:600;">{html.escape(l['transliteration'])}</td>
          <td>{html.escape(l['english_meaning'])}</td>
          <td style="font-size:11px;color:#5C645E;">{html.escape(l.get('regional_variations', ''))}</td>
        </tr>"""

    doc = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @page {{ size: A4; margin: 18mm 14mm; }}
  body {{ font-family: {FONT_STACK}; color: #161B18; background: #fff; line-height: 1.45; }}
  .hero {{ background: #FAF7F2; border: 2px solid #E5E0D8; border-left: 8px solid #C84B31; padding: 20px; border-radius: 12px; margin-bottom: 18px; }}
  h1 {{ margin: 0 0 6px 0; font-size: 24px; color: #C84B31; }}
  .sub {{ font-size: 13px; color: #5C645E; margin: 0; }}
  .lang-strip {{ margin-top: 10px; font-size: 12px; font-weight: 700; color: #146C78; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  th {{ background: #161B18; color: #FAF7F2; text-align: left; padding: 8px; font-size: 11px; }}
  td {{ border-bottom: 1px solid #E5E0D8; padding: 8px; vertical-align: top; }}
  .footer {{ margin-top: 18px; font-size: 11px; color: #5C645E; text-align: center; }}
</style>
</head>
<body>
  <div class="hero">
    <h1>TamilBridge: 30 Essential Spoken Tamil Phrases</h1>
    <p class="sub">"Learn real spoken Tamil from your own language, wherever you live."</p>
    <div class="lang-strip">
      Welcome • Selamat Datang • Bienvenue • Willkommen • ようこそ • 환영합니다 • සාදරයෙන් පිළිගනිමු
    </div>
  </div>
  <table>
    <thead>
      <tr>
        <th style="width:12%;">ID</th>
        <th style="width:22%;">Spoken Tamil</th>
        <th style="width:22%;">Pronunciation</th>
        <th style="width:20%;">Meaning</th>
        <th style="width:24%;">Regional & Spoken Notes</th>
      </tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>
  <div class="footer">
    © TamilBridge (@tamilbridge.global) • Original Educational Resource • Spoken & Regional Variations Included
  </div>
</body>
</html>"""

    os.makedirs(OUT_DIR, exist_ok=True)
    out_pdf = os.path.join(OUT_DIR, "tamilbridge-7-language-starter-guide.pdf")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(doc, wait_until="load")
        page.pdf(path=out_pdf, format="A4", print_background=True)
        browser.close()
    return out_pdf


def build_worksheets_pdf() -> str:
    doc = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @page {{ size: A4; margin: 18mm 16mm; }}
  body {{ font-family: {FONT_STACK}; color: #161B18; line-height: 1.5; }}
  h1 {{ color: #C84B31; font-size: 22px; margin-bottom: 4px; }}
  h2 {{ color: #146C78; font-size: 15px; margin-top: 18px; border-bottom: 1px solid #E5E0D8; padding-bottom: 4px; }}
  .box {{ background: #FAF7F2; border: 1px solid #E5E0D8; padding: 14px; border-radius: 10px; margin-top: 10px; font-size: 13px; }}
  li {{ margin-bottom: 6px; }}
</style>
</head>
<body>
  <h1>TamilBridge — 7-Day Beginner Practice Worksheets</h1>
  <p style="font-size:12px;color:#5C645E;">Print or fill out on your tablet. Speak every Tamil line aloud 3 times.</p>

  <h2>Part 1: Spoken vs. Meaning Match</h2>
  <div class="box">
    <ol>
      <li>எப்படி இருக்கீங்க? — ___________________________</li>
      <li>என் பேரு... — ___________________________</li>
      <li>தெரியாது — ___________________________</li>
      <li>நல்லா இருக்கேன் — ___________________________</li>
      <li>சரி — ___________________________</li>
    </ol>
  </div>

  <h2>Part 2: Choose the Natural Spoken Form</h2>
  <div class="box">
    <ol>
      <li>Polite "What is your name?": ( உன் பேரு என்ன? / உங்க பேரு என்ன? )</li>
      <li>"Lesson" (long vowel): ( படம் / பாடம் )</li>
      <li>Sri Lankan spoken "Yes": ( ஓம் / இல்ல )</li>
      <li>Make "வா" (come) polite: வா + ______ = ____________</li>
      <li>"Please speak slowly": கொஞ்சம் ____________ பேசுங்க.</li>
    </ol>
  </div>

  <h2>Part 3: Street Café Mini-Dialogue Completion</h2>
  <div class="box">
    <p><b>Shopkeeper:</b> வணக்கம்! என்ன வேணும்? (Hello! What do you want?)</p>
    <p><b>You:</b> ஒரு டீ ____________. இது ____________? (One tea please. How much is this?)</p>
    <p><b>Shopkeeper:</b> இருபது ரூபாய். (Twenty rupees.)</p>
    <p><b>You:</b> ____________, ரொம்ப தேங்க்ஸ்! (Okay, thanks a lot!)</p>
  </div>

  <h2>Answer Key</h2>
  <div class="box" style="font-size:12px;">
    <b>Part 1:</b> 1. How are you? | 2. My name is... | 3. I don't know | 4. I'm doing well | 5. Okay<br/>
    <b>Part 2:</b> 1. உங்க பேரு என்ன? | 2. பாடம் | 3. ஓம் | 4. வாங்க | 5. மெதுவா<br/>
    <b>Part 3:</b> கொடுங்க (ko-ḍuṅ-ga) • எவ்வளவு (ev-va-ḷa-vu) • சரி (sa-ri)
  </div>
</body>
</html>"""
    os.makedirs(OUT_DIR, exist_ok=True)
    out_pdf = os.path.join(OUT_DIR, "tamilbridge-7-day-worksheets.pdf")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(doc, wait_until="load")
        page.pdf(path=out_pdf, format="A4", print_background=True)
        browser.close()
    return out_pdf


if __name__ == "__main__":
    p1 = build_starter_guide_pdf()
    p2 = build_worksheets_pdf()
    print("[PDF GENERATED]", p1)
    print("[PDF GENERATED]", p2)
