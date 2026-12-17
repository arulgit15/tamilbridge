"""
English -> Tamil Lesson Loader & Retention-Optimized Generator for TamilBridge.
Loads curated lessons from curriculum/lessons/*.json and the 31-lesson master
catalog from curriculum/lessons_30_master.json. Generates high-retention English
lessons via Gemini Free Tier + Strict QA when a master lesson lacks an 'en' block.
"""

import glob
import json
import os
from typing import Any

from gemini_client import generate_json, is_configured
from strict_qa_validator import QAResult, run_strict_qa


ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LESSONS_DIR = os.path.join(ROOT_DIR, "curriculum", "lessons")
MASTER_30_FILE = os.path.join(ROOT_DIR, "curriculum", "lessons_30_master.json")


def load_seeded_lessons() -> list[dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    if os.path.exists(MASTER_30_FILE):
        with open(MASTER_30_FILE, "r", encoding="utf-8") as f:
            for item in json.load(f):
                by_id[item["lesson_id"]] = item

    for path in sorted(glob.glob(os.path.join(LESSONS_DIR, "*.json"))):
        with open(path, "r", encoding="utf-8") as f:
            item = json.load(f)
            by_id[item["lesson_id"]] = item

    return sorted(by_id.values(), key=lambda x: x["lesson_id"])


def generate_english_lesson_via_gemini(master: dict[str, Any], qa_feedback: str = "") -> dict[str, Any]:
    """Generate a psychology-driven English -> Tamil Reel & Carousel script via Gemini."""
    system_prompt = (
        "You are a viral short-form Tamil language creator and Instagram growth strategist for TamilBridge. "
        "Teach practical SPOKEN Tamil in plain English. Apply viewer psychology: "
        "1) Open in 0-2s with a Mistake Callout, Social Stakes, or Counter-Intuitive POV hook (never a dry textbook greeting). "
        "2) Contrast stiff textbook Tamil vs. warm everyday spoken Tamil + respectful regional notes (Indian & Sri Lankan). "
        "3) Optimize for DM Shares (relatable partner/friend/travel moments) and Saves (crisp cheat-sheet takeaway)."
    )
    feedback_note = f"\nFIX THESE PREVIOUS QA ISSUES:\n{qa_feedback}\n" if qa_feedback else ""
    prompt = f"""
Create a high-retention English -> Tamil Reel/Carousel lesson JSON for:
{json.dumps({k: v for k, v in master.items() if k != 'localizations'}, ensure_ascii=False, indent=2)}
{feedback_note}
STRICT RULES:
- Do NOT mention any PDF or link-in-bio download.
- Use a comment-first + DM-share/save CTA (e.g., "Send this to someone learning Tamil & comment 'PART 2'!").
- Keep `voiceover_script` punchy: 45 to 65 words (~20-25 seconds spoken). Never exceed 75 words.
- In `voiceover_script`, ALWAYS write every spoken Tamil word in Tamil Unicode script (e.g. வணக்கம், வேணும், இல்ல) — NEVER bare Latin transliteration inside `voiceover_script`.
- Provide 8 concise caption cues (`subtitles`) matching the 8 fast visual beats (~2.5s each).

Return STRICT JSON for ONLY this 'en' object:
{{
  "localized_title": "...",
  "natural_explanation": "concise 1-2 sentence relatable English explanation",
  "tamil_script": "{master['tamil_script']}",
  "pronunciation_guide": "clean syllable-hyphenated phonetic guide",
  "voiceover_script": "45-65 word punchy script: 2s mistake/POV hook -> textbook vs spoken reveal -> real example -> 2s recall challenge -> share/save/comment CTA",
  "onscreen_text": {{
    "hook": "<= 65 chars scroll-stopping Mistake/POV hook (NO lesson IDs)",
    "hero_tamil": "{master['tamil_script']}",
    "phonetic": "syllable-hyphenated phonetic guide",
    "example": "short relatable example in Tamil + English",
    "quiz": "short 3-second active recall challenge"
  }},
  "subtitles": [
    {{"start": 0.0, "end": 2.5, "text": "Beat 1 hook line"}},
    {{"start": 2.5, "end": 5.0, "text": "Beat 2 textbook mistake"}},
    {{"start": 5.0, "end": 8.0, "text": "Beat 3 real spoken Tamil"}},
    {{"start": 8.0, "end": 11.0, "text": "Beat 4 syllable breakdown"}},
    {{"start": 11.0, "end": 14.5, "text": "Beat 5 real-life POV example"}},
    {{"start": 14.5, "end": 17.5, "text": "Beat 6 say it out loud challenge"}},
    {{"start": 17.5, "end": 20.5, "text": "Beat 7 quick recap to save"}},
    {{"start": 20.5, "end": 23.5, "text": "Beat 8 send to a friend & comment CTA"}}
  ],
  "caption": "Line 1 searchable hook + quick spoken vs textbook recap + comment prompt + DM share/save CTA (NO PDF)",
  "keywords_hashtags": ["#LearnTamil", "#SpokenTamil", "#TamilForBeginners", "#TamilLanguage", "#TamilBridge"],
  "cta": "Save this & send to a friend learning Tamil!",
  "quiz_prompt": "...",
  "reel_production_instructions": "..."
}}
"""
    return generate_json(prompt, system_instruction=system_prompt, temperature=0.35)


def obtain_verified_lesson(
    slot_num: int,
    day_index: int = 0,
    allow_offline_deterministic: bool = True,
    used_lesson_ids: set[str] | None = None,
) -> tuple[dict[str, Any], QAResult]:
    """
    Pick an English -> Tamil lesson from the 31-lesson catalog, avoiding recently posted
    lesson IDs, auto-generating missing 'en' scripts via Gemini + Strict QA (up to 3 tries).
    """
    all_lessons = load_seeded_lessons()
    if not all_lessons:
        raise RuntimeError("No curriculum lessons found in curriculum/.")

    used = used_lesson_ids or set()
    start_idx = (day_index + slot_num - 1) % len(all_lessons)
    candidate = all_lessons[start_idx]
    for offset in range(len(all_lessons)):
        probe = all_lessons[(start_idx + offset) % len(all_lessons)]
        if probe["lesson_id"] not in used:
            candidate = probe
            break

    if "en" in (candidate.get("localizations") or {}):
        qa = run_strict_qa(candidate, allow_offline_deterministic=allow_offline_deterministic)
        if qa.passed:
            return candidate, qa

    if is_configured():
        work_lesson = dict(candidate)
        work_lesson["localizations"] = dict(candidate.get("localizations") or {})
        feedback = ""
        last_qa = QAResult(passed=False, score=0.0, summary="Not run")
        for _ in range(3):
            en_loc = generate_english_lesson_via_gemini(work_lesson, qa_feedback=feedback)
            work_lesson["localizations"]["en"] = en_loc
            qa = run_strict_qa(work_lesson, allow_offline_deterministic=False)
            last_qa = qa
            if qa.passed:
                return work_lesson, qa
            feedback = "; ".join(qa.deterministic_errors + qa.llm_issues)
        return work_lesson, last_qa

    pre_localized = [l for l in all_lessons if "en" in (l.get("localizations") or {})]
    if pre_localized:
        picked = pre_localized[(day_index + slot_num - 1) % len(pre_localized)]
        qa = run_strict_qa(picked, allow_offline_deterministic=True)
        return picked, qa

    raise RuntimeError("No cached English lesson found and GOOGLE_API_KEY is not set.")
