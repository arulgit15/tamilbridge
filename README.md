# TamilBridge — English-to-Tamil Spoken Tamil Automation

> **"Sound like a native Tamil speaker, not a textbook."**

Zero-database, retention-engineered English → Spoken Tamil education engine on Instagram & Facebook (`@tamilbridge`).

## Stack
- **Lesson Catalog:** Git-tracked JSON in `curriculum/` (31 modules A–N master lessons)
- **Script Generation & Strict QA:** Google Gemini API Free Tier (`GOOGLE_API_KEY`)
- **Voice-Over:** `gemini-3.8-flash-tts` primary + inline English/Tamil `edge-tts` fallback
- **Video & Carousel Engine:** 8-beat 9:16 Reels (`video_renderer.py`) + 6-slide Carousels (`carousel_renderer.py`) via Playwright + FFmpeg
- **Public Media CDN:** GitHub Pages (`gh-pages` branch, auto-pruned after 14 days)
- **Scheduler & Monitoring:** GitHub Actions (5 daily slots) + Google Sheets Apps Script (`MonitorDigest.gs`)

## Quick Test
```bash
python automation/pipeline.py --slot 2 --dry-run
python automation/pipeline.py --slot 1 --dry-run
```
