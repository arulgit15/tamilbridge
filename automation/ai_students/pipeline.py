"""
AI Students & Parents Automated 3-Slot Daily Reels Pipeline.
Runs independently of TamilBridge slots without modifying TamilBridge schedules:
  Slot 1 (07:30 AM IST): Smart Study Prompts & Homework Habits
  Slot 2 (05:00 PM IST): Early AI Skills & Future Career Readiness
  Slot 3 (10:15 PM IST): Parent Mindset & Guided AI Safety
"""

import argparse
from datetime import datetime, timedelta, timezone
import os
import sys
import requests

AI_DIR = os.path.dirname(os.path.abspath(__file__))
AUTOMATION_DIR = os.path.abspath(os.path.join(AI_DIR, ".."))
ROOT_DIR = os.path.abspath(os.path.join(AUTOMATION_DIR, ".."))
OUTPUT_DIR = os.path.join(ROOT_DIR, "output", "ai_students")

if AUTOMATION_DIR not in sys.path:
    sys.path.insert(0, AUTOMATION_DIR)
if AI_DIR not in sys.path:
    sys.path.insert(0, AI_DIR)

from generator import generate_ai_reel_packet  # noqa: E402
from meta_publisher import publish_reel, upload_to_github_pages  # noqa: E402
from renderer import render_ai_reel  # noqa: E402
from tts_audio import build_lesson_audio  # noqa: E402


SLOT_LABELS = {
    1: "Study Prompts",
    2: "Career Readiness",
    3: "Parent Guide",
}


def fetch_recent_ai_ids() -> set[str]:
    """Fetch published AI-* IDs from Google Sheet Upload_Log to avoid repeats."""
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
            if row.get("Status") == "published"
            and str(row.get("Lesson ID", "")).strip().startswith("AI-")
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
    parser = argparse.ArgumentParser(description="AI Students & Parents 3-Slot Reels Pipeline")
    parser.add_argument("--slot", type=int, default=1, choices=[1, 2, 3])
    parser.add_argument("--dry-run", action="store_true", help="Render locally without publishing to Meta")
    args = parser.parse_args()

    ist_now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
    today = ist_now.date()
    day_index = today.toordinal()
    auto_publish = os.environ.get("AUTO_PUBLISH", "false").lower() == "true"
    is_dry = args.dry_run or not auto_publish

    slot_label = SLOT_LABELS[args.slot]
    print(f"=== AI STUDENTS PIPELINE | Slot {args.slot} ({slot_label}) | Date={today} | DryRun={is_dry} ===")

    used_ids = fetch_recent_ai_ids()
    try:
        packet, qa_score = generate_ai_reel_packet(
            slot_num=args.slot,
            day_index=day_index,
            used_ids=used_ids,
        )
    except Exception as exc:
        print(f"[BLOCKED] Failed to generate AI Student packet: {exc}")
        log_run({
            "run_date": str(today),
            "slot_number": f"AI-{args.slot}",
            "format": "AI_REEL",
            "lesson_id": "AI-UNKNOWN",
            "language_code": "en-ai",
            "status": "qa_failed",
            "qa_score": 0,
            "error_message": str(exc)[:240],
        })
        sys.exit(1)

    topic_id = packet["id"]
    print(f"[QA PASS] {topic_id} ({packet['pillar']}) | Score={qa_score:.1f} | {packet['hook']}")

    slug = f"{today}_{topic_id}_ai_slot{args.slot}"
    audio_dir = os.path.join(OUTPUT_DIR, "audio", slug)
    audio_path, duration = build_lesson_audio(
        voiceover_text=packet["voiceover_script"],
        tamil_phrase="",
        work_dir=audio_dir,
        prefix=slug,
    )

    mp4_path = os.path.join(OUTPUT_DIR, "reels", f"{slug}.mp4")
    srt_path = os.path.join(OUTPUT_DIR, "reels", f"{slug}.srt")
    frames_dir = os.path.join(OUTPUT_DIR, "reels", f"{slug}_frames")
    render_ai_reel(
        packet=packet,
        audio_path=audio_path,
        audio_duration=duration,
        out_mp4_path=mp4_path,
        out_srt_path=srt_path,
        work_dir=frames_dir,
        slot_num=args.slot,
    )
    print(f"[RENDERED AI REEL] {mp4_path} ({duration:.1f}s) + {srt_path}")

    hashtags = " ".join(packet.get("hashtags", []))
    full_caption = f"{packet['caption']}\n\n{hashtags}".strip()

    if is_dry:
        log_run({
            "run_date": str(today),
            "slot_number": f"AI-{args.slot}",
            "format": "AI_REEL",
            "lesson_id": topic_id,
            "language_code": "en-ai",
            "status": "dry_run",
            "qa_score": qa_score,
        })
        print("[DRY-RUN COMPLETE] Skipped Meta upload (AUTO_PUBLISH != 'true' or --dry-run set).")
        return

    public_urls = upload_to_github_pages([(mp4_path, "reel.mp4")], slug=slug)
    result = publish_reel(public_urls[0], full_caption)

    log_run({
        "run_date": str(today),
        "slot_number": f"AI-{args.slot}",
        "format": "AI_REEL",
        "lesson_id": topic_id,
        "language_code": "en-ai",
        "status": "published",
        "qa_score": qa_score,
        "ig_post_url": result.get("ig_post_url"),
        "fb_post_url": result.get("fb_post_url"),
    })
    print(f"[PUBLISHED AI REEL] IG={result.get('ig_post_url')} | FB={result.get('fb_post_url')}")


if __name__ == "__main__":
    main()
