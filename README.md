# TamilBridge — Global Multilingual Spoken Tamil Learning Engine

> **"Learn real spoken Tamil from your own language, wherever you live."**

Zero-database, 100% free-tier automated 7-language Tamil education platform serving **English, Malay, French, German, Japanese, Korean, and Sinhala** learners on a single global Instagram & Facebook brand (`@tamilbridge.global`).

## Zero-DB Stack
- **Lesson Catalog:** Git-tracked JSON in `curriculum/`
- **Script, 7-Language Localization & Strict QA:** Google Gemini API Free Tier (`GOOGLE_API_KEY`)
- **Voice-Over & Media Rendering:** `edge-tts` + Playwright Chromium + FFmpeg (3 Reel templates + 2 Carousel templates)
- **Public Media CDN (for Meta Graph API):** GitHub Pages (`gh-pages` branch, auto-pruned after 14 days)
- **Scheduler & Analytics Sync:** GitHub Actions (5 daily slots = 3 Reels + 2 Carousels)
- **Monitoring & Subscriber Log:** Google Sheets + Apps Script (`automation/apps_script/MonitorDigest.gs`)

## Quick Start
1. Push this repo to GitHub and enable **Settings → Pages → Deploy from a branch (`gh-pages` / `(root)`)**.
2. Create a Google Sheet, paste `automation/apps_script/MonitorDigest.gs` into **Extensions → Apps Script**, deploy as a Web App (`Anyone`), and copy its URL.
3. Add GitHub Secrets:
   - `GOOGLE_API_KEY`
   - `META_ACCESS_TOKEN`, `INSTAGRAM_ACCOUNT_ID`, `FACEBOOK_PAGE_ID`
   - `APPS_SCRIPT_WEBHOOK_URL`
   - Repo Variables: `AUTO_PUBLISH=false` (set `true` after testing), `ACTIVE_SLOTS=1,2,3,4,5` (or `"2,4"` during Week 1 ramp-up).
4. Test Meta credentials locally:
   ```bash
   python automation/test_meta_connection.py
   ```
5. Run local dry-run tests across all 3 Reel & 2 Carousel styles:
   ```bash
   python automation/pipeline.py --slot 1 --lang si --dry-run
   python automation/pipeline.py --slot 2 --lang en --dry-run
   python automation/pipeline.py --slot 3 --lang ja --dry-run
   python automation/pipeline.py --slot 5 --lang ko --dry-run
   ```
6. Run the Web Funnel & Monitoring Dashboard locally:
   ```bash
   cd web
   npm install
   npm run dev
   ```
