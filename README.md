# Ostrune Digital — Instagram & Facebook Automation (Tamil & Tanglish)

Automated **6-post/week** Meta publishing engine for **Ostrune** (`https://ostrune.netlify.app/`), targeting Tamil business owners, startups, e-commerce founders, and creators using natural **Tanglish + English clarity**.

## Weekly Schedule (`IST = UTC+5:30`)
- **Monday 06:30 PM:** Reel #1 (`ostrune-website-teardown-reel`)
- **Tuesday 06:30 PM:** Carousel #1 (`1080×1350`, 6–8 slides)
- **Wednesday 06:30 PM:** Reel #2 (`ostrune-ai-search-seo-reel`)
- **Thursday 06:30 PM:** Single-Image Post (`1080×1350`)
- **Friday 06:30 PM:** Reel #3 (`ostrune-founder-whiteboard-reel`)
- **Saturday 11:00 AM:** Carousel #2 (`1080×1350`, 6–8 slides)
- **Sunday:** Weekly Meta Insights sync (`sync_meta_analytics.yml`)

## Local Dry-Run Testing
```bash
python src/pipeline.py --format reel --style teardown --dry-run
python src/pipeline.py --format reel --style ai_search --dry-run
python src/pipeline.py --format reel --style whiteboard --dry-run
python src/pipeline.py --format carousel --dry-run
python src/pipeline.py --format single_image --dry-run
```
