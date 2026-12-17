"""
Two-Stage Automated Strict QA Validator for TamilBridge (English -> Tamil).
Stage 1: Deterministic Tamil Unicode, schema, hook/word-count, and policy checks.
Stage 2: Adversarial Gemini Strict Critic for spoken Tamil accuracy & English clarity.
"""

from dataclasses import dataclass, field
import re
from typing import Any

from gemini_client import GeminiError, generate_json, is_configured


TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")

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


def validate_deterministic(lesson: dict[str, Any]) -> list[str]:
    """Run deterministic structural, Tamil Unicode, hook length, and policy checks."""
    errors: list[str] = []
    if not TAMIL_RE.search(lesson.get("tamil_script", "")):
        errors.append("Master lesson missing valid Tamil Unicode script.")
    if not lesson.get("spoken_equivalent"):
        errors.append("Master lesson missing natural spoken_equivalent.")
    if not lesson.get("transliteration"):
        errors.append("Master lesson missing transliteration.")

    locs = lesson.get("localizations") or {}
    loc = locs.get("en")
    if not loc:
        errors.append("Missing English ('en') lesson block.")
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
            errors.append(f"[en] Empty required field: {f}")

    if not TAMIL_RE.search(loc.get("tamil_script", "")):
        errors.append("[en] tamil_script lacks Tamil Unicode characters.")

    vo_text = str(loc.get("voiceover_script", "")).strip()
    if not TAMIL_RE.search(vo_text):
        errors.append("[en] voiceover_script must contain Tamil Unicode script for accurate Tamil pronunciation.")
    if len(vo_text.split()) > 90:
        errors.append(f"[en] voiceover_script too long ({len(vo_text.split())} words; max 90 for ~25s Reel retention).")

    onscreen = loc.get("onscreen_text") or {}
    for key in ("hook", "hero_tamil", "phonetic"):
        if not str(onscreen.get(key, "")).strip():
            errors.append(f"[en] onscreen_text.{key} is empty.")

    if len(str(onscreen.get("hook", ""))) > 90:
        errors.append("[en] onscreen_text.hook exceeds 90 chars (hurts 1.7s mobile readability).")

    hashtags = loc.get("keywords_hashtags") or []
    if len(hashtags) < 3:
        errors.append("[en] Too few SEO hashtags (<3).")

    combined_lower = f"{loc.get('caption', '')} {vo_text}".lower()
    for banned in BANNED_HYPE_PHRASES:
        if banned in combined_lower:
            errors.append(f"[en] Contains banned misleading claim: '{banned}'.")

    # Ensure no stray non-English/non-Tamil scripts appear in English lessons
    all_text = f"{loc.get('localized_title', '')} {loc.get('natural_explanation', '')} {loc.get('pronunciation_guide', '')} {vo_text} {loc.get('caption', '')} {' '.join(str(s.get('text', '')) for s in (loc.get('subtitles') or []))}"
    if re.search(r"[\u0D80-\u0DFF\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]", all_text):
        errors.append("[en] Unexpected non-English/non-Tamil script character detected.")

    return errors


def validate_with_llm_critic(lesson: dict[str, Any]) -> tuple[bool, float, list[str], str]:
    """Adversarial strict QA prompt using Gemini free tier."""
    loc = (lesson.get("localizations") or {}).get("en", {})
    system_prompt = (
        "You are a strict Tamil linguistics professor and short-form social retention editor. "
        "Reject any lesson that: (1) teaches stiff literary Tamil as spoken Tamil, "
        "(2) alters the Tamil phrase inconsistently, (3) has inaccurate phonetic transliteration, "
        "(4) presents one regional dialect as the only correct Tamil, or "
        "(5) opens with a boring classroom greeting instead of a scroll-stopping hook."
    )
    user_prompt = (
        f"Audit this English -> Tamil lesson.\n\n"
        f"MASTER:\n"
        f"- Lesson ID: {lesson.get('lesson_id')}\n"
        f"- Objective: {lesson.get('learning_objective')}\n"
        f"- Tamil Script: {lesson.get('tamil_script')}\n"
        f"- Transliteration: {lesson.get('transliteration')}\n"
        f"- Spoken Equivalent: {lesson.get('spoken_equivalent')}\n"
        f"- Regional Variations: {lesson.get('regional_variations')}\n\n"
        f"ENGLISH LESSON:\n"
        f"- Hook: {(loc.get('onscreen_text') or {}).get('hook')}\n"
        f"- Explanation: {loc.get('natural_explanation')}\n"
        f"- Pronunciation Guide: {loc.get('pronunciation_guide')}\n"
        f"- Voiceover Script: {loc.get('voiceover_script')}\n"
        f"- Caption: {loc.get('caption')}\n\n"
        "Respond strictly with JSON:\n"
        "{\n"
        '  "passed": boolean (true only if score >= 85 and zero Tamil/transliteration errors),\n'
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


def run_strict_qa(lesson: dict[str, Any], allow_offline_deterministic: bool = True) -> QAResult:
    """Execute full deterministic + LLM strict QA gate for English -> Tamil."""
    det_errors = validate_deterministic(lesson)
    if det_errors:
        return QAResult(
            passed=False,
            score=0.0,
            deterministic_errors=det_errors,
            llm_checked=False,
            summary="Failed deterministic structural/Tamil checks.",
        )

    if not is_configured():
        if allow_offline_deterministic:
            return QAResult(
                passed=True,
                score=85.0,
                deterministic_errors=[],
                llm_checked=False,
                summary="Deterministic checks passed (GOOGLE_API_KEY unset; LLM critic skipped).",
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
        passed, score, issues, summary = validate_with_llm_critic(lesson)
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
