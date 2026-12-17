"""
TamilBridge English -> Tamil Automated 5-Slot Daily Content Pipeline.
Slots:
  Slot 1 (09:00 AM IST): Carousel #1 (Ivory Editorial)
  Slot 2 (12:30 PM IST): Reel #1 (Classic Ivory Spoken Drill)
  Slot 3 (03:30 PM IST): Reel #2 (Spoken vs Textbook Contrast)
  Slot 4 (06:30 PM IST): Carousel #2 (Teal Grammar/Regional)
  Slot 5 (09:00 PM IST): Reel #3 (Dark Charcoal 3-Second Quiz)
"""

import argparse
from datetime import date
import os
import sys
import requests

from carousel_renderer import render_carousel
from lesson_generator import obtain_verified_lesson
from meta_publisher import publish_carousel, publish_reel, upload_to_github_pages
from tts_audio import build_lesson_audio
from video_renderer import render_reel_video


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")

SLOT_FORMAT = {
    1: "CAROUSEL",
    2: "REEL",
    3: "REEL",
    4: "CAROUSEL",
    5: "REEL",
}


def fetch_recent_published_ids() -> set[str]:
    """Fetch published lesson_ids from Google Sheet Upload_Log to avoid duplicates."""
    webhook = os.environ.get("APPS_SCRIPT_WEBHOOK_URL", "").strip()
    if not webhook:
        return set()
    try:
        r = requests.get(webhook, timeout=15)
        if not r.ok:
            return set()
        runs = r.json().get("runs") or []
        return {
            str(row.get("Lesson ID", "")).strip()
            for row in runs
            if row.get("Status") == "published" and str(row.get("Lesson ID", "")).strip()
        }
    except Exception:
        return set()


def log_run(payload: dict) -> None:
    webhook = os.environ.get("APPS_SCRIPT_WEBHOOK_URL", "").strip()
    if not webhook:
        print("[WARN] APPS_SCRIPT_WEBHOOK_URL is not set; skipping Google Sheet log.")
        return
    try:
        resp = requests.post(webhook, json={"type": "upload_log", **payload}, timeout=15)
        print(f"[SHEET LOG] HTTP {resp.status_code} | {resp.text[:120]}")
    except Exception as exc:
        print(f"[WARN] Apps Script webhook log failed: {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="TamilBridge English -> Tamil Publishing Pipeline")
    parser.add_argument("--slot", type=int, default=2, choices=[1, 2, 3, 4, 5])
    parser.add_argument("--dry-run", action="store_true", help="Render & validate without posting to Meta")
    args = parser.parse_args()

    active_raw = os.environ.get("ACTIVE_SLOTS", "").strip()
    if active_raw:
        allowed = {int(x.strip()) for x in active_raw.split(",") if x.strip().isdigit()}
        if args.slot not in allowed and not args.dry_run:
            print(f"[SKIP] Slot {args.slot} not in ACTIVE_SLOTS={sorted(allowed)}.")
            return

    today = date.today()
    day_index = today.toordinal()
    fmt = SLOT_FORMAT[args.slot]
    auto_publish = os.environ.get("AUTO_PUBLISH", "false").lower() == "true"
    is_dry = args.dry_run or not auto_publish

    print(f"=== TAMILBRIDGE EN->TA PIPELINE | Slot {args.slot} ({fmt}) | DryRun={is_dry} ===")

    used_ids = fetch_recent_published_ids()
    lesson, qa = obtain_verified_lesson(
        slot_num=args.slot,
        day_index=day_index,
        allow_offline_deterministic=True,
        used_lesson_ids=used_ids,
    )
    lesson_id = lesson.get("lesson_id", "UNKNOWN")

    if not qa.passed:
        err = f"Strict QA failed (score={qa.score}): {qa.deterministic_errors + qa.llm_issues}"
        print(f"[BLOCKED] {err}")
        log_run({
            "run_date": str(today),
            "slot_number": args.slot,
            "format": fmt,
            "lesson_id": lesson_id,
            "language_code": "en",
            "status": "qa_failed",
            "qa_score": qa.score,
            "error_message": err,
        })
        sys.exit(1)

    print(f"[QA PASS] {lesson_id} (en->ta) | Score={qa.score} | {qa.summary}")

    loc = lesson["localizations"]["en"]
    full_caption = f"{loc['caption']}\n\n{' '.join(loc.get('keywords_hashtags', []))}"
    slug = f"{today}_{lesson_id}_en_slot{args.slot}"

    if fmt == "REEL":
        audio_dir = os.path.join(OUTPUT_DIR, "audio", slug)
        audio_path, duration = build_lesson_audio(
            loc["voiceover_script"],
            lesson["tamil_phrase"],
            audio_dir,
            slug,
        )
        mp4_path = os.path.join(OUTPUT_DIR, "reels", f"{slug}.mp4")
        srt_path = os.path.join(OUTPUT_DIR, "reels", f"{slug}.srt")
        render_reel_video(
            lesson=lesson,
            audio_path=audio_path,
            audio_duration=duration,
            out_mp4_path=mp4_path,
            out_srt_path=srt_path,
            work_dir=os.path.join(OUTPUT_DIR, "reels", f"{slug}_frames"),
            slot_num=args.slot,
        )
        print(f"[RENDERED REEL] {mp4_path} ({duration:.1f}s) + {srt_path}")
        upload_files = [(mp4_path, "reel.mp4")]
    else:
        c_dir = os.path.join(OUTPUT_DIR, "carousels", slug)
        slide_paths = render_carousel(lesson, c_dir, slot_num=args.slot)
        print(f"[RENDERED CAROUSEL] {len(slide_paths)} slides in {c_dir}")
        upload_files = [(p, f"slide_{i}.png") for i, p in enumerate(slide_paths, start=1)]

    if is_dry:
        log_run({
            "run_date": str(today),
            "slot_number": args.slot,
            "format": fmt,
            "lesson_id": lesson_id,
            "language_code": "en",
            "status": "dry_run",
            "qa_score": qa.score,
        })
        print("[DRY-RUN COMPLETE] Skipped Meta upload (AUTO_PUBLISH != 'true' or --dry-run set).")
        return

    public_urls = upload_to_github_pages(upload_files, slug=slug)
    result = publish_reel(public_urls[0], full_caption) if fmt == "REEL" else publish_carousel(public_urls, full_caption)

    log_run({
        "run_date": str(today),
        "slot_number": args.slot,
        "format": fmt,
        "lesson_id": lesson_id,
        "language_code": "en",
        "status": "published",
        "qa_score": qa.score,
        "ig_post_url": result.get("ig_post_url"),
        "fb_post_url": result.get("fb_post_url"),
    })
    print(f"[PUBLISHED] IG={result.get('ig_post_url')} | FB={result.get('fb_post_url')}")


if __name__ == "__main__":
    main()
