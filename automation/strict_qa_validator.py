"""
Two-Stage Automated Strict QA Validator for TamilBridge.
Stage 1: Deterministic Unicode, schema, hook/SEO, and safety checks.
Stage 2: Adversarial Gemini Strict Critic for Tamil accuracy & native localization quality.
"""

from dataclasses import dataclass, field
import re
from typing import Any

from gemini_client import GeminiError, generate_json, is_configured


TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
SINHALA_RE = re.compile(r"[\u0D80-\u0DFF]")
JAPANESE_RE = re.compile(r"[\u3040-\u30FF\u4E00-\u9FFF]")
KOREAN_RE = re.compile(r"[\uAC00-\uD7AF\u1100-\u11FF]")

BANNED_HYPE_PHRASES = [
    "fluent in 7 days",
    "guaranteed fluency",
    "100% fluent overnight",
    "secret hack natives hate",
]


@dataclass
class QAResult:
    passed: bool
    score: float
    deterministic_errors: list[str] = field(default_factory=list)
    llm_checked: bool = False
    llm_issues: list[str] = field(default_factory=list)
    summary: str = ""


def _check_target_script(lang_code: str, loc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    sample = f"{loc.get('localized_title', '')} {loc.get('natural_explanation', '')} {loc.get('caption', '')}"
    if lang_code == "si" and not SINHALA_RE.search(sample):
        errors.append("Sinhala localization missing Sinhala Unicode script.")
    elif lang_code == "ja" and not JAPANESE_RE.search(sample):
        errors.append("Japanese localization missing Japanese script.")
    elif lang_code == "ko" and not KOREAN_RE.search(sample):
        errors.append("Korean localization missing Hangul script.")
    return errors


def validate_deterministic(lesson: dict[str, Any], lang_code: str) -> list[str]:
    """Run deterministic structural, Unicode, SEO, and policy checks."""
    errors: list[str] = []
    if not TAMIL_RE.search(lesson.get("tamil_script", "")):
        errors.append("Master lesson missing valid Tamil Unicode script.")
    if not lesson.get("spoken_equivalent"):
        errors.append("Master lesson missing natural spoken_equivalent.")
    if not lesson.get("transliteration"):
        errors.append("Master lesson missing transliteration.")

    locs = lesson.get("localizations") or {}
    loc = locs.get(lang_code)
    if not loc:
        errors.append(f"Missing localization block for language '{lang_code}'.")
        return errors

    required_fields = [
        "localized_title",
        "natural_explanation",
        "tamil_script",
        "pronunciation_guide",
        "voiceover_script",
        "caption",
        "cta",
    ]
    for f in required_fields:
        val = str(loc.get(f, "")).strip()
        if not val:
            errors.append(f"[{lang_code}] Empty required field: {f}")

    if not TAMIL_RE.search(loc.get("tamil_script", "")):
        errors.append(f"[{lang_code}] Localization tamil_script lacks Tamil characters.")

    vo_text = str(loc.get("voiceover_script", "")).strip()
    if not TAMIL_RE.search(vo_text):
        errors.append(f"[{lang_code}] voiceover_script must contain Tamil Unicode script so Tamil pronunciation plays accurately.")
    if lang_code in ("en", "ms", "fr", "de") and len(vo_text.split()) > 105:
        errors.append(f"[{lang_code}] voiceover_script too long ({len(vo_text.split())} words; max 105).")
    elif lang_code in ("ja", "ko", "si") and len(vo_text) > 380:
        errors.append(f"[{lang_code}] voiceover_script too long ({len(vo_text)} chars; max 380).")

    onscreen = loc.get("onscreen_text") or {}
    for key in ("hook", "hero_tamil", "phonetic"):
        if not str(onscreen.get(key, "")).strip():
            errors.append(f"[{lang_code}] onscreen_text.{key} is empty.")

    if len(str(onscreen.get("hook", ""))) > 90:
        errors.append(f"[{lang_code}] onscreen_text.hook exceeds 90 chars (bad mobile readability).")

    hashtags = loc.get("keywords_hashtags") or []
    if len(hashtags) < 3:
        errors.append(f"[{lang_code}] Too few SEO hashtags (<3).")

    combined_lower = f"{loc.get('caption', '')} {loc.get('voiceover_script', '')}".lower()
    for banned in BANNED_HYPE_PHRASES:
        if banned in combined_lower:
            errors.append(f"[{lang_code}] Contains banned misleading claim: '{banned}'.")

    errors.extend(_check_target_script(lang_code, loc))
    return errors


def validate_with_llm_critic(lesson: dict[str, Any], lang_code: str) -> tuple[bool, float, list[str], str]:
    """Adversarial strict QA prompt using Gemini free tier."""
    loc = (lesson.get("localizations") or {}).get(lang_code, {})
    system_prompt = (
        "You are a strict Tamil linguistics professor and native multilingual editor. "
        "Reject any lesson that: (1) uses stiff literary Tamil while claiming it is spoken Tamil, "
        "(2) changes the Tamil phrase into a different phrase across languages, "
        "(3) has broken transliteration, (4) sounds like awkward literal machine translation in the target language, "
        "or (5) presents one regional dialect as the only correct Tamil. Return strict JSON."
    )
    user_prompt = (
        f"Audit this Tamil lesson and its '{lang_code}' localization.\n\n"
        f"MASTER:\n"
        f"- Lesson ID: {lesson.get('lesson_id')}\n"
        f"- Objective: {lesson.get('learning_objective')}\n"
        f"- Tamil Script: {lesson.get('tamil_script')}\n"
        f"- Transliteration: {lesson.get('transliteration')}\n"
        f"- Spoken Equivalent: {lesson.get('spoken_equivalent')}\n"
        f"- Regional Variations: {lesson.get('regional_variations')}\n\n"
        f"LOCALIZATION ({lang_code}):\n"
        f"- Title: {loc.get('localized_title')}\n"
        f"- Explanation: {loc.get('natural_explanation')}\n"
        f"- Tamil Script: {loc.get('tamil_script')}\n"
        f"- Pronunciation Guide: {loc.get('pronunciation_guide')}\n"
        f"- Voiceover Script: {loc.get('voiceover_script')}\n"
        f"- Caption: {loc.get('caption')}\n\n"
        "Respond strictly with JSON:\n"
        "{\n"
        '  "passed": boolean (true only if score >= 85 and zero factual/Tamil errors),\n'
        '  "score": number (0-100),\n'
        '  "issues": ["specific issue if any"],\n'
        '  "summary": "concise audit verdict"\n'
        "}"
    )

    verdict = generate_json(user_prompt, system_instruction=system_prompt, temperature=0.1)
    score = float(verdict.get("score", 0))
    passed = bool(verdict.get("passed", False)) and score >= 85
    issues = [str(i) for i in (verdict.get("issues") or [])]
    summary = str(verdict.get("summary", ""))
    return passed, score, issues, summary


def run_strict_qa(lesson: dict[str, Any], lang_code: str, allow_offline_deterministic: bool = True) -> QAResult:
    """Execute full deterministic + LLM strict QA gate."""
    det_errors = validate_deterministic(lesson, lang_code)
    if det_errors:
        return QAResult(
            passed=False,
            score=0.0,
            deterministic_errors=det_errors,
            llm_checked=False,
            summary="Failed deterministic structural/Unicode checks.",
        )

    if not is_configured():
        if allow_offline_deterministic:
            return QAResult(
                passed=True,
                score=85.0,
                deterministic_errors=[],
                llm_checked=False,
                summary="Deterministic checks passed (GOOGLE_API_KEY unset; LLM critic skipped in offline dry-run).",
            )
        return QAResult(
            passed=False,
            score=0.0,
            deterministic_errors=[],
            llm_checked=False,
            llm_issues=["GOOGLE_API_KEY is required for live automated LLM QA."],
            summary="Blocked: LLM QA not configured.",
        )

    try:
        passed, score, issues, summary = validate_with_llm_critic(lesson, lang_code)
        return QAResult(
            passed=passed,
            score=score,
            deterministic_errors=[],
            llm_checked=True,
            llm_issues=issues,
            summary=summary,
        )
    except GeminiError as exc:
        return QAResult(
            passed=False,
            score=0.0,
            llm_checked=False,
            llm_issues=[f"Gemini QA call error: {exc}"],
            summary="QA halted due to API error.",
        )
