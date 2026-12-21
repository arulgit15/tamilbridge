"""
Ostrune Instagram & Facebook Automation Pipeline (Tamil & Tanglish).
Supports 3 weekly formats:
  - "reel": 20-35s 9:16 video using one of 3 custom Ostrune Reel skills
            (teardown | ai_search | whiteboard) + dual-script Tanglish VO/subtitles
  - "carousel": 6-8 slide 1080x1350 deck
  - "single_image": 1080x1350 verified project / graphic / tip post
"""

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
import sys

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SRC_DIR, ".."))
STATE_PATH = os.path.join(ROOT_DIR, "state", "posted_history.json")
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from card_renderer import render_carousel, render_single_image  # noqa: E402
from content_generator import generate_content_packet, load_topics, pick_topic  # noqa: E402
from meta_publisher import publish_carousel, publish_reel, publish_single_image, upload_to_github_pages  # noqa: E402
from reel_engine import render_reel_video  # noqa: E402
from tts_engine import synthesize_reel_audio  # noqa: E402


def load_history() -> list[dict]:
    if not os.path.exists(STATE_PATH):
        return []
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_history(history: list[dict]) -> None:
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def _auto_format_and_style(ist_now: datetime) -> tuple[str, str]:
    wd = ist_now.weekday()  # Mon=0 .. Sun=6
    if wd == 0:
        return "reel", "teardown"
    if wd == 1:
        return "carousel", "auto"
    if wd == 2:
        return "reel", "ai_search"
    if wd == 3:
        return "single_image", "auto"
    if wd == 4:
        return "reel", "whiteboard"
    if wd == 5:
        return "carousel", "auto"
    return "reel", "teardown"


def main() -> None:
    parser = argparse.ArgumentParser(description="Ostrune IG & FB Automation Pipeline")
    parser.add_argument("--format", choices=["auto", "reel", "carousel", "single_image"], default="auto")
    parser.add_argument("--style", choices=["auto", "teardown", "ai_search", "whiteboard"], default="auto")
    parser.add_argument("--topic-id", default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ist_now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
    history = load_history()
    recent_hooks = [row.get("hook", "") for row in history if row.get("hook")]

    if args.format == "auto":
        fmt, auto_style = _auto_format_and_style(ist_now)
        reel_style = auto_style if args.style == "auto" else args.style
    else:
        fmt = args.format
        reel_style = "teardown" if (fmt == "reel" and args.style == "auto") else args.style

    topics = load_topics()
    topic_obj = pick_topic(topics, history, fmt=fmt, reel_style=reel_style, topic_id=args.topic_id)
    if fmt == "reel" and args.style == "auto":
        reel_style = topic_obj.get("reel_style", "teardown")

    print(
        f"=== OSTRUNE IG/FB PIPELINE | ID={topic_obj['id']} | Cat=#{topic_obj['category_num']} "
        f"| Format={fmt} | Style={reel_style} | DryRun={args.dry_run} ==="
    )

    packet = generate_content_packet(topic_obj, fmt=fmt, reel_style=reel_style, recent_hooks=recent_hooks)
    slug = f"{ist_now.date()}_{topic_obj['id']}_{fmt}"
    out_dir = os.path.join(OUTPUT_DIR, slug)

    files_to_host: list[tuple[str, str]] = []
    if fmt == "reel":
        audio_path, beat_timings = synthesize_reel_audio(packet["beats"], out_dir)
        mp4_path, cover_path = render_reel_video(packet, audio_path, beat_timings, out_dir)
        files_to_host.append((mp4_path, "reel.mp4"))
        print(f"[COVER PREVIEW] {cover_path}")
    elif fmt == "carousel":
        slide_paths = render_carousel(packet, out_dir)
        for sp in slide_paths:
            files_to_host.append((sp, os.path.basename(sp)))
    else:
        img_path = render_single_image(packet, out_dir)
        files_to_host.append((img_path, "post.png"))

    print(f"[CAPTION PREVIEW] {packet['caption'].replace(chr(10), ' ')[:120]}...")

    if args.dry_run:
        print(f"[DRY-RUN COMPLETE] Outputs saved in {out_dir}. Skipped Meta publishing.")
        return

    public_urls = upload_to_github_pages(files_to_host, slug)
    if fmt == "reel":
        pub = publish_reel(public_urls[0], packet["caption"])
    elif fmt == "carousel":
        pub = publish_carousel(public_urls, packet["caption"])
    else:
        pub = publish_single_image(public_urls[0], packet["caption"])

    history.append({
        "date": str(ist_now.date()),
        "id": topic_obj["id"],
        "category_num": topic_obj["category_num"],
        "format": fmt,
        "reel_style": reel_style if fmt == "reel" else "",
        "hook": packet.get("hook") or packet.get("topic", ""),
        "status": "published",
        "ig_post_url": pub.get("ig_post_url", ""),
        "fb_post_url": pub.get("fb_post_url", ""),
    })
    save_history(history)
    print(f"[DONE] IG={pub.get('ig_post_url')} | FB={pub.get('fb_post_url')}")


if __name__ == "__main__":
    main()
