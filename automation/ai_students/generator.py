"""
Gemini Free-Tier Script Generator & Strict QA Validator for AI-for-School-Students Reels.
Targets parents and teen students (ages 10-17) with practical, anti-cheating,
project-first AI education — zero scammy claims, high 2026 Social SEO & DM-share hooks.
"""

import json
import os
import sys
from typing import Any

AUTOMATION_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if AUTOMATION_DIR not in sys.path:
    sys.path.insert(0, AUTOMATION_DIR)

from gemini_client import generate_json, is_configured  # noqa: E402


TOPICS_FILE = os.path.join(os.path.dirname(__file__), "topics.json")

BANNED_CLAIMS = [
    "guaranteed job",
    "become a millionaire",
    "get rich quick",
    "replace teachers completely",
    "100% guaranteed income",
]


def load_topics() -> list[dict[str, Any]]:
    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_ai_script(packet: dict[str, Any]) -> tuple[bool, list[str]]:
    errors: list[str] = []
    for k in ("hook", "wrong_way", "smart_prompt", "real_outcome", "takeaway", "cta", "voiceover_script", "caption"):
        if not str(packet.get(k, "")).strip():
            errors.append(f"Empty required field: {k}")

    vo = str(packet.get("voiceover_script", "")).strip()
    wc = len(vo.split())
    if wc < 25 or wc > 85:
        errors.append(f"voiceover_script word count {wc} outside 25-85 target for ~22s Reel.")

    if len(str(packet.get("hook", ""))) > 78:
        errors.append("Hook exceeds 78 chars (hurts mobile 1.7s skip rate).")

    tags = packet.get("hashtags") or []
    if not (3 <= len(tags) <= 6):
        errors.append(f"Hashtags count {len(tags)} should be 3-6 for 2026 Instagram SEO.")

    lower_all = f"{vo} {packet.get('caption', '')} {packet.get('hook', '')}".lower()
    for b in BANNED_CLAIMS:
        if b in lower_all:
            errors.append(f"Contains banned hype claim: '{b}'.")

    return len(errors) == 0, errors


def _offline_fallback_packet(topic_obj: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": topic_obj["id"],
        "pillar": topic_obj["pillar"],
        "target_grade": topic_obj["target_grade"],
        "hook": "Stop letting your child copy-paste ChatGPT!",
        "wrong_way": "Asking AI: 'Write my science homework answer.'",
        "smart_prompt": "Quiz me on this chapter with 5 questions. Wait for my answer and explain only what I miss.",
        "real_outcome": "Turns passive screen time into active exam mastery and real problem-solving skill.",
        "takeaway": "Teach kids to command AI as a tutor, not a shortcut.",
        "cta": "Send to a parent & comment 'PROMPT' for more!",
        "voiceover_script": (
            "Stop letting your child copy-paste homework from ChatGPT! "
            "When kids ask AI to write the answer, they learn nothing. "
            "Instead, teach them this one prompt: Quiz me on this chapter with 5 questions, "
            "wait for my reply, and explain only what I miss. "
            "That turns AI into a personal tutor for school and future careers. "
            "Save this prompt and send it to another parent!"
        ),
        "subtitles": [
            "Stop letting kids copy-paste ChatGPT!",
            "Wrong prompt: 'Write my homework answer.'",
            "Smart prompt: 'Quiz me with 5 questions first.'",
            "Wait for my reply before showing hints.",
            "Turns passive screens into active thinking.",
            "Builds real skills for school & future jobs.",
            "Save this exact prompt for tonight!",
            "Send to a parent & comment 'PROMPT'!"
        ],
        "caption": (
            "How school students can use AI to study faster without cheating 👇\n\n"
            "❌ Wrong: \"Write my homework answer.\"\n"
            "✅ Smart Prompt: \"Quiz me on this topic with 5 questions. Wait for my answer and explain only what I miss.\"\n\n"
            "Save this for homework time and tell me what grade your child is in below!"
        ),
        "hashtags": ["#AIForStudents", "#ParentingTips", "#FutureSkills", "#StudyWithAI", "#EdTech"]
    }


def generate_ai_reel_packet(slot_num: int, day_index: int, used_ids: set[str]) -> tuple[dict[str, Any], float]:
    topics = [t for t in load_topics() if t["slot"] == slot_num] or load_topics()
    start = day_index % len(topics)
    chosen = topics[start]
    for offset in range(len(topics)):
        cand = topics[(start + offset) % len(topics)]
        if cand["id"] not in used_ids:
            chosen = cand
            break

    if not is_configured():
        pkt = _offline_fallback_packet(chosen)
        ok, errs = validate_ai_script(pkt)
        if not ok:
            raise RuntimeError(f"Offline AI packet invalid: {errs}")
        return pkt, 85.0

    system_prompt = (
        "You are a sharp EdTech growth strategist creating short 22-second Reels for PARENTS and school students (ages 10-17). "
        "Tone: trustworthy, practical, zero hype, anti-cheating, empowering. "
        "Optimize for 2026 Instagram/Facebook ranking: 1.7s pattern-interrupt hook, DM-shareable parent/student value, "
        "and searchable Social SEO line-1 captions with 3-5 focused hashtags."
    )
    feedback = ""
    last_errs: list[str] = []
    for _ in range(3):
        prompt = f"""
Create an 8-beat Instagram/Facebook Reel script packet for:
- ID: {chosen['id']}
- Pillar: {chosen['pillar']}
- Topic: {chosen['topic']}
- Audience: {chosen['target_grade']}
{f'FIX PREVIOUS ERRORS: {feedback}' if feedback else ''}

Return STRICT JSON:
{{
  "id": "{chosen['id']}",
  "pillar": "{chosen['pillar']}",
  "target_grade": "{chosen['target_grade']}",
  "hook": "<= 70 chars scroll-stopping parent/student hook (NO lesson IDs)",
  "wrong_way": "What most students/parents do wrong (short)",
  "smart_prompt": "Exact copyable AI prompt or concrete workflow step",
  "real_outcome": "How this builds school grades, career, or mini-business skills",
  "takeaway": "1-sentence punchy summary to save",
  "cta": "Send to a parent/student & comment 'AI' for Part 2!",
  "voiceover_script": "45-65 word spoken script (~20-25s). Natural spoken English only.",
  "subtitles": ["8 short punchy lines (1 per beat, <= 58 chars each)"],
  "caption": "Line 1 searchable SEO phrase + exact prompt recap + engagement question + save/share CTA",
  "hashtags": ["#AIForStudents", "#FutureSkills", "#ParentingTips", "#StudyWithAI"]
}}
"""
        pkt = generate_json(prompt, system_instruction=system_prompt, temperature=0.4)
        ok, errs = validate_ai_script(pkt)
        if ok:
            return pkt, 95.0
        last_errs = errs
        feedback = "; ".join(errs)

    raise RuntimeError(f"AI Student script failed QA after 3 attempts: {last_errs}")
