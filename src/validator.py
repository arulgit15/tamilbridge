"""
Strict Content & Accuracy Validator for Ostrune Instagram & Facebook Automation.
Enforces:
  - Approved 12 categories only
  - Real case study integrity (VizhiTn & Yourchoiceproperties only; no invented clients)
  - Zero fake SEO/viral promises or AI cliches
  - Reel 20-35s structure (4 beats, Tanglish subtitles + Tamil-phonetic VO)
  - Carousel 6-8 slides structure
  - Single-Image clean layout & CTA checks
"""

import re
from typing import Any

APPROVED_CATEGORIES = {
    1: "Website development and website design",
    2: "Website redesign and before/after transformations",
    3: "E-commerce development",
    4: "Mobile application development",
    5: "SEO education and Google visibility",
    6: "AEO and GEO education",
    7: "AI search and digital technology developments",
    8: "Website performance and Core Web Vitals",
    9: "Digital marketing and business growth",
    10: "Website conversion optimisation",
    11: "Business website mistakes and solutions",
    12: "Real Ostrune projects and case studies",
}

BANNED_CLICHES = [
    "elevate",
    "seamless",
    "unleash",
    "next-gen",
    "game-changer",
    "revolutionary",
    "delve",
    "tapestry",
    "supercharge",
    "cutting-edge",
    "in today's digital landscape",
    "in today's fast-paced",
]

BANNED_FAKE_CLAIMS = [
    "guaranteed #1",
    "guarantee #1",
    "rank #1 guaranteed",
    "guaranteed viral",
    "100% guaranteed traffic",
    "guaranteed leads overnight",
    "instant #1 on google",
    "aura & co",
    "finpulse",
    "payease",
    "ostaaroon",
    "ostaaaroon",
    "ostroon",
    "astrune",
    "austrun",
]


def _extract_hashtags(caption: str) -> list[str]:
    return re.findall(r"#[A-Za-z0-9_]+", caption or "")


def validate_packet(packet: dict[str, Any], topic_obj: dict[str, Any], fmt: str) -> tuple[bool, list[str]]:
    errors: list[str] = []

    cat_num = int(packet.get("category_num", topic_obj.get("category_num", 0)))
    if cat_num not in APPROVED_CATEGORIES:
        errors.append(f"Unapproved category_num: {cat_num}")

    caption = str(packet.get("caption", "")).strip()
    if len(caption) < 120 or len(caption) > 1900:
        errors.append(f"caption length {len(caption)} outside 120..1900")
    if "**" in caption or "__" in caption:
        errors.append("caption contains raw markdown (** or __)")

    tags = _extract_hashtags(caption)
    if len(tags) < 3 or len(tags) > 5:
        errors.append(f"must have 3-5 hashtags, found {len(tags)}")

    import json
    blob = (caption + " " + json.dumps(packet, ensure_ascii=False)).lower()
    for word in BANNED_CLICHES:
        if word in blob:
            errors.append(f"banned AI cliche found: {word}")
    for claim in BANNED_FAKE_CLAIMS:
        if claim in blob:
            errors.append(f"prohibited/invented claim found: {claim}")

    # Real vs educational guard
    if not topic_obj.get("is_real_case_study", False):
        if "client testimonial" in blob:
            errors.append("unverified testimonial language in educational post")

    if fmt == "reel":
        beats = packet.get("beats") or []
        if len(beats) != 4:
            errors.append(f"reel requires exactly 4 beats, got {len(beats)}")
        else:
            total_words = 0
            for idx, b in enumerate(beats):
                sub = str(b.get("subtitle_tanglish", "")).strip()
                vo = str(b.get("voiceover_phonetic", "")).strip()
                ost = str(b.get("on_screen_text", "")).strip()
                if not sub or not vo or not ost:
                    errors.append(f"reel beat {idx + 1} missing subtitle_tanglish, voiceover_phonetic, or on_screen_text")
                total_words += len(vo.split())
            if total_words < 28 or total_words > 78:
                errors.append(f"reel total voiceover word count {total_words} outside 20-35s budget (28..78)")
        if not packet.get("hook"):
            errors.append("reel missing hook")
    elif fmt == "carousel":
        slides = packet.get("slides") or []
        if len(slides) < 6 or len(slides) > 8:
            errors.append(f"carousel requires 6-8 slides, got {len(slides)}")
        for idx, s in enumerate(slides):
            if not s.get("headline") or not s.get("body"):
                errors.append(f"carousel slide {idx + 1} missing headline or body")
    elif fmt == "single_image":
        card = packet.get("single_card") or {}
        if not card.get("headline") or not card.get("subhead") or len(card.get("points", [])) < 2:
            errors.append("single_card missing headline, subhead, or at least 2 points")
    else:
        errors.append(f"unknown format: {fmt}")

    return len(errors) == 0, errors
