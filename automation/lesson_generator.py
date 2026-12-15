"""
Lesson Loader & Gemini Free-Tier Auto-Localizer for TamilBridge (Zero-DB).
Loads curated 7-language lessons from curriculum/lessons/*.json and the 31-lesson
master catalog from curriculum/lessons_30_master.json. If a master lesson lacks
a cached localization for target_lang, localizes via Gemini Free Tier + Strict QA.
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

LANGUAGE_NAMES = {
    "en": "English (Global)",
    "ms": "Malay (Malaysia & Brunei)",
    "fr": "French (France & Francophone)",
    "de": "German (Germany, Austria, Switzerland)",
    "ja": "Japanese (Japan)",
    "ko": "Korean (South Korea)",
    "si": "Sinhala (Sri Lanka)",
}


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


def localize_master_via_gemini(master: dict[str, Any], target_lang: str, qa_feedback: str = "") -> dict[str, Any]:
    """Localize an existing master lesson into target_lang via Gemini Free Tier."""
    lang_label = LANGUAGE_NAMES.get(target_lang, target_lang)
    system_prompt = (
        "You are a senior Tamil educator and native multilingual editor for TamilBridge. "
        "Write natural, native-quality explanations (never literal MT), preserve the exact Tamil script, "
        "highlight spoken vs. formal Tamil + regional awareness, and write high-retention hooks + SEO captions."
    )
    feedback_note = f"\nFIX THESE PREVIOUS QA ISSUES:\n{qa_feedback}\n" if qa_feedback else ""
    prompt = f"""
Localize this master Tamil lesson into {target_lang} ({lang_label}):
{json.dumps({k: v for k, v in master.items() if k != 'localizations'}, ensure_ascii=False, indent=2)}
{feedback_note}
IMPORTANT GROWTH & VOICEOVER RULES:
- Do NOT mention any PDF or link-in-bio download.
- End with a comment-first & save-first CTA in {lang_label} (e.g. ask viewers to comment their answer or comment their language for Part 2, and save the post).
- Make the hook curiosity-driven so viewers watch to the end.
- Keep `voiceover_script` concise: 50 to 75 words (around 20-28 seconds spoken). NEVER exceed 85 words.
- In `voiceover_script`, ALWAYS write every spoken Tamil word in Tamil Unicode script (e.g. வணக்கம், வேணும், இல்ல) — NEVER write bare Latin transliteration inside `voiceover_script`, so TTS pronounces Tamil authentically!

Return STRICT JSON for ONLY this localization object:
{{
  "localized_title": "...",
  "natural_explanation": "...",
  "tamil_script": "{master['tamil_script']}",
  "pronunciation_guide": "...",
  "voiceover_script": "20-30s spoken hook, Tamil pronunciation cue, explanation, example, 2s recall quiz, comment+save CTA",
  "onscreen_text": {{
    "hook": "<= 70 chars scroll-stopping hook in {lang_label}",
    "hero_tamil": "{master['tamil_script']}",
    "phonetic": "hyphenated phonetic guide",
    "example": "short example in Tamil + target language",
    "quiz": "short active recall prompt"
  }},
  "subtitles": [
    {{"start": 0.0, "end": 4.0, "text": "..."}},
    {{"start": 4.0, "end": 9.0, "text": "..."}},
    {{"start": 9.0, "end": 14.0, "text": "..."}},
    {{"start": 14.0, "end": 19.0, "text": "..."}}
  ],
  "caption": "SEO line 1 searchable hook + value bullets + engagement question + comment-for-Part-2 & save CTA (NO PDF mention)",
  "keywords_hashtags": ["#LearnTamil", "#SpokenTamil", "..."],
  "cta": "Save this & comment your answer below!",
  "quiz_prompt": "...",
  "reel_production_instructions": "..."
}}
"""
    return generate_json(prompt, system_instruction=system_prompt, temperature=0.35)


def obtain_verified_lesson(
    slot_num: int,
    target_lang: str,
    day_index: int = 0,
    allow_offline_deterministic: bool = True,
    used_pairs: set[tuple[str, str]] | None = None,
    recent_lesson_ids: set[str] | None = None,
) -> tuple[dict[str, Any], QAResult]:
    """
    Pick a non-duplicate lesson from the 31-lesson catalog; prefers lessons not
    recently used in ANY language first, then avoids exact (lesson_id, lang) repeats.
    """
    all_lessons = load_seeded_lessons()
    if not all_lessons:
        raise RuntimeError("No curriculum lessons found in curriculum/.")

    used = used_pairs or set()
    recent_ids = recent_lesson_ids or set()
    start_idx = (day_index + slot_num - 1) % len(all_lessons)
    candidate = None

    # Pass 1: prefer lesson_id not posted recently in ANY language
    for offset in range(len(all_lessons)):
        probe = all_lessons[(start_idx + offset) % len(all_lessons)]
        if probe["lesson_id"] not in recent_ids and (probe["lesson_id"], target_lang) not in used:
            candidate = probe
            break

    # Pass 2: fallback to any lesson not yet posted in target_lang
    if candidate is None:
        candidate = all_lessons[start_idx]
        for offset in range(len(all_lessons)):
            probe = all_lessons[(start_idx + offset) % len(all_lessons)]
            if (probe["lesson_id"], target_lang) not in used:
                candidate = probe
                break

    # 1) Already has cached localization for target_lang
    if target_lang in (candidate.get("localizations") or {}):
        qa = run_strict_qa(candidate, target_lang, allow_offline_deterministic=allow_offline_deterministic)
        if qa.passed:
            return candidate, qa

    # 2) If Gemini key is configured, auto-localize candidate into target_lang (up to 3 QA retries)
    if is_configured():
        work_lesson = dict(candidate)
        work_lesson["localizations"] = dict(candidate.get("localizations") or {})
        feedback = ""
        last_qa = QAResult(passed=False, score=0.0, summary="Not run")
        for _ in range(3):
            loc = localize_master_via_gemini(work_lesson, target_lang, qa_feedback=feedback)
            work_lesson["localizations"][target_lang] = loc
            qa = run_strict_qa(work_lesson, target_lang, allow_offline_deterministic=False)
            last_qa = qa
            if qa.passed:
                return work_lesson, qa
            feedback = "; ".join(qa.deterministic_errors + qa.llm_issues)
        return work_lesson, last_qa

    # 3) Offline dry-run fallback: pick from pre-localized 7-language lessons
    pre_localized = [l for l in all_lessons if target_lang in (l.get("localizations") or {})]
    if pre_localized:
        picked = pre_localized[(day_index + slot_num - 1) % len(pre_localized)]
        qa = run_strict_qa(picked, target_lang, allow_offline_deterministic=True)
        return picked, qa

    raise RuntimeError(f"No cached localization for '{target_lang}' and GOOGLE_API_KEY is not set.")
