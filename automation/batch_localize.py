"""
Batch 7-Language Localization & Strict QA Tool for TamilBridge.
Expands master lessons in curriculum/lessons_30_master.json into full 7-language
lesson files under curriculum/lessons/<LESSON_ID>.json using Gemini Free Tier
(respecting rate limits) and validates every entry via strict_qa_validator.
"""

import argparse
import json
import os
import time
from typing import Any

from gemini_client import generate_json, is_configured
from strict_qa_validator import run_strict_qa


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MASTER_30_FILE = os.path.join(ROOT_DIR, "curriculum", "lessons_30_master.json")
LESSONS_DIR = os.path.join(ROOT_DIR, "curriculum", "lessons")
ALL_LANGS = ["en", "ms", "fr", "de", "ja", "ko", "si"]


def localize_single_language(master: dict[str, Any], lang_code: str) -> dict[str, Any]:
    system_prompt = (
        "You are a senior Tamil educator and native multilingual translator. "
        "Localize naturally (never literal MT), keep the Tamil script identical, "
        "respect regional spoken variations (Indian & Sri Lankan Tamil), and craft strong social hooks + SEO captions."
    )
    prompt = f"""
Localize this Tamil lesson into language code '{lang_code}':
{json.dumps({k: v for k, v in master.items() if k != 'localizations'}, ensure_ascii=False, indent=2)}

Return STRICT JSON for ONLY this localization object:
{{
  "localized_title": "...",
  "natural_explanation": "...",
  "tamil_script": "{master['tamil_script']}",
  "pronunciation_guide": "...",
  "voiceover_script": "...",
  "onscreen_text": {{
    "hook": "<= 70 chars",
    "hero_tamil": "{master['tamil_script']}",
    "phonetic": "...",
    "example": "...",
    "quiz": "..."
  }},
  "subtitles": [
    {{"start": 0.0, "end": 4.0, "text": "..."}},
    {{"start": 4.0, "end": 9.0, "text": "..."}},
    {{"start": 9.0, "end": 14.0, "text": "..."}},
    {{"start": 14.0, "end": 19.0, "text": "..."}}
  ],
  "caption": "...",
  "keywords_hashtags": ["#LearnTamil", "#SpokenTamil", "..."],
  "cta": "...",
  "quiz_prompt": "...",
  "reel_production_instructions": "..."
}}
"""
    return generate_json(prompt, system_instruction=system_prompt, temperature=0.3)


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch localize master lessons into 7 languages")
    parser.add_argument("--limit", type=int, default=5, help="Max master lessons to process in one run")
    parser.add_argument("--sleep", type=float, default=4.5, help="Delay seconds between Gemini free-tier calls")
    args = parser.parse_args()

    if not is_configured():
        print("[ERROR] GOOGLE_API_KEY is required to run batch Gemini localization.")
        return

    with open(MASTER_30_FILE, "r", encoding="utf-8") as f:
        masters = json.load(f)

    os.makedirs(LESSONS_DIR, exist_ok=True)
    processed = 0
    for master in masters:
        lid = master["lesson_id"]
        out_file = os.path.join(LESSONS_DIR, f"{lid}.json")
        if os.path.exists(out_file):
            with open(out_file, "r", encoding="utf-8") as ef:
                lesson = json.load(ef)
        else:
            lesson = dict(master)
            lesson.setdefault("localizations", {})

        changed = False
        for lang in ALL_LANGS:
            if lang in lesson["localizations"]:
                continue
            loc = localize_single_language(lesson, lang)
            lesson["localizations"][lang] = loc
            qa = run_strict_qa(lesson, lang, allow_offline_deterministic=False)
            print(f"[{lid} | {lang}] QA passed={qa.passed} score={qa.score} | {qa.summary}")
            changed = True
            time.sleep(args.sleep)

        if changed:
            with open(out_file, "w", encoding="utf-8") as wf:
                json.dump(lesson, wf, ensure_ascii=False, indent=2)
            processed += 1
            if processed >= args.limit:
                break

    print(f"[DONE] Processed {processed} lesson files.")


if __name__ == "__main__":
    main()
