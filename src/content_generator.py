"""
Ostrune Digital Content Generator (Tamil & Tanglish Business Audience).
Generates validated JSON packets for:
  - "reel": 20-35s 9:16 video script (teardown | ai_search | whiteboard),
            dual-script Tanglish subtitles + Tamil-phonetic VO
  - "carousel": 6-8 slide 1080x1350 swipe deck
  - "single_image": 1080x1350 project spotlight / educational / service / tip graphic
"""

import json
import os
import re
from typing import Any

import requests

from validator import validate_packet

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOPICS_PATH = os.path.join(ROOT_DIR, "content", "topics.json")


def load_topics() -> list[dict[str, Any]]:
    with open(TOPICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def pick_topic(
    topics: list[dict[str, Any]],
    history: list[dict[str, Any]],
    fmt: str,
    reel_style: str | None = None,
    topic_id: str | None = None,
) -> dict[str, Any]:
    if topic_id:
        for t in topics:
            if t["id"] == topic_id:
                return t

    used_ids = {row.get("id", "") for row in history if row.get("status") == "published"}
    recent_cats = [row.get("category_num") for row in history[-3:]]

    pool = [t for t in topics if t["id"] not in used_ids] or list(topics)
    fmt_matches = [t for t in pool if t.get("preferred_format") == fmt]
    if fmt_matches:
        pool = fmt_matches
    if fmt == "reel" and reel_style and reel_style != "auto":
        styled = [t for t in pool if t.get("reel_style") == reel_style]
        if styled:
            pool = styled

    fresh_cat = [t for t in pool if t.get("category_num") not in recent_cats]
    return (fresh_cat or pool)[0]


def _offline_fallback(topic_obj: dict[str, Any], fmt: str, style_override: str | None = None) -> dict[str, Any]:
    topic = topic_obj["topic"]
    angle = topic_obj["core_angle"]
    audience = topic_obj["target_audience"]
    cat_num = int(topic_obj["category_num"])
    cat_name = topic_obj["category"]
    hook = topic_obj.get("tanglish_hook") or f"{topic} — idha miss pannadheenga!"
    reel_style = style_override if (style_override and style_override != "auto") else topic_obj.get("reel_style", "teardown")
    is_real = bool(topic_obj.get("is_real_case_study", False))
    proj_name = topic_obj.get("project_name", "")

    if fmt == "reel":
        if is_real and proj_name == "Yourchoiceproperties":
            beats = [
                {
                    "label": "HOOK",
                    "on_screen_text": "Manual Calls-la Time Waste Aagudha?",
                    "subtitle_tanglish": "Daily phone calls-la property details solli tired aayitingala?",
                    "voiceover_phonetic": "Daily phone calls-ல property details சொல்லி tired ஆயிட்டீங்களா?",
                    "visual_cue": "Phone call log chaos vs clean booking icon",
                    "metric_badge": "REAL BUILD",
                },
                {
                    "label": "PROBLEM",
                    "on_screen_text": "Slow Galleries = Lost Leads",
                    "subtitle_tanglish": "Unorganized photos-um slow pages-um irundha buyers wait panna maattanga.",
                    "voiceover_phonetic": "Unorganized photos-ம் slow pages-ம் இருந்தா buyers wait பண்ண மாட்டாங்க.",
                    "visual_cue": "Mobile gallery spinner stalling on 4G",
                    "metric_badge": "PROBLEM",
                },
                {
                    "label": "SOLUTION",
                    "on_screen_text": "Yourchoiceproperties.in Portal",
                    "subtitle_tanglish": "Ostrune build panna portal-la fast gallery, search filters, automated tour booking ellame set!",
                    "voiceover_phonetic": "Ostrune build பண்ண portal-ல fast gallery, filters, automated booking எல்லாமே set.",
                    "visual_cue": "Verified project showcase card with checkmarks",
                    "metric_badge": "0.8s LOAD",
                },
                {
                    "label": "CTA",
                    "on_screen_text": "Save & DM 'SITE' for Review",
                    "subtitle_tanglish": "Unga business-kum clean booking flow venuma? Follow panni DM 'SITE' anuppunga.",
                    "voiceover_phonetic": "உங்க business-க்கும் clean booking flow வேணுமா? Follow பண்ணி DM SITE அனுப்புங்க.",
                    "visual_cue": "Ostrune CTA card + ostrune.netlify.app",
                    "metric_badge": "OSTRUNE",
                },
            ]
        elif reel_style == "ai_search":
            beats = [
                {
                    "label": "HOOK",
                    "on_screen_text": "AI Search Skip Pannudha?",
                    "subtitle_tanglish": "Keywords mattum potta ChatGPT unga business-a recommend pannuma?",
                    "voiceover_phonetic": "Keywords மட்டும் போட்டா ChatGPT உங்க business-அ recommend பண்ணுமா?",
                    "visual_cue": "Google + AI Search typing animation",
                    "metric_badge": "AEO & GEO",
                },
                {
                    "label": "PROBLEM",
                    "on_screen_text": "Vague Pages = Invisible Brand",
                    "subtitle_tanglish": "Clear answers illadha old websites-a Google AI Overviews skip pannidum.",
                    "voiceover_phonetic": "Clear answers இல்லாத old websites-அ Google AI Overviews skip பண்ணிடும்.",
                    "visual_cue": "AI citation comparison: bloated blog skipped",
                    "metric_badge": "SKIPPED",
                },
                {
                    "label": "SOLUTION",
                    "on_screen_text": "SEO + AEO + GEO Structure",
                    "subtitle_tanglish": "Direct FAQ answers, Schema markup, local trust signals add pannaa AI unga brand-a read pannum.",
                    "voiceover_phonetic": "Direct FAQ answers, Schema markup, local trust add பண்ணா AI உங்க brand-அ read பண்ணும்.",
                    "visual_cue": "3-step structured citation card animated ticks",
                    "metric_badge": "AI CITED",
                },
                {
                    "label": "CTA",
                    "on_screen_text": "Save & Check Bio Link",
                    "subtitle_tanglish": "Free website & AI search review venuma? Indha Reel-a save panni ostrune.netlify.app paarunga.",
                    "voiceover_phonetic": "Free site review வேணுமா? இந்த Reel-அ save பண்ணி link in bio check பண்ணுங்க.",
                    "visual_cue": "Ostrune Purple CTA lockup",
                    "metric_badge": "OSTRUNE",
                },
            ]
        elif reel_style == "whiteboard":
            beats = [
                {
                    "label": "HOOK",
                    "on_screen_text": "Domain Login Unga Kaila Irukka?",
                    "subtitle_tanglish": "Unga website-oda domain matrum hosting login unga kaila irukka?",
                    "voiceover_phonetic": "உங்க website-ஓட domain மற்றும் hosting login உங்க கையில இருக்கா?",
                    "visual_cue": "Whiteboard dialogue bubble sketch",
                    "metric_badge": "REAL TALK",
                },
                {
                    "label": "PROBLEM",
                    "on_screen_text": "Cheap Site = Double Cost Later",
                    "subtitle_tanglish": "Cheap-a 3 days-la site pottaalum speed illana, edit panna mudiyama thirumba build pannanum.",
                    "voiceover_phonetic": "Cheap-ஆ 3 days-ல site போட்டாலும் speed இல்லன்னா, திரும்ப build பண்ண வேண்டி வரும்.",
                    "visual_cue": "Sketch X marks drawn live on mobile problems",
                    "metric_badge": "TRAP",
                },
                {
                    "label": "SOLUTION",
                    "on_screen_text": "3 Must-Ask Agency Checks",
                    "subtitle_tanglish": "First: Domain ownership. Second: Mobile speed check. Third: Clear SEO & analytics setup.",
                    "voiceover_phonetic": "First domain ownership. Second mobile speed check. Third clear SEO setup.",
                    "visual_cue": "Handwritten teal checkmarks ticking 1-2-3",
                    "metric_badge": "3 CHECKS",
                },
                {
                    "label": "CTA",
                    "on_screen_text": "Share With a Founder",
                    "subtitle_tanglish": "Puthiya website build panna pora friend-ku share pannunga. Details bio link-la irukku.",
                    "voiceover_phonetic": "புதிய website build பண்ணப் போற friend-க்கு share பண்ணுங்க. Details link in bio-ல இருக்கு.",
                    "visual_cue": "Ostrune closing note card",
                    "metric_badge": "OSTRUNE",
                },
            ]
        else:
            beats = [
                {
                    "label": "HOOK",
                    "on_screen_text": "Ads Run Pannalum Leads Illaya?",
                    "subtitle_tanglish": "Meta Ads-la budget spend panreenga... aana leads varalaya?",
                    "voiceover_phonetic": "Meta Ads-ல budget spend பண்றீங்க... ஆனா leads வரலையா?",
                    "visual_cue": "4G Mobile phone frame with loading spinner",
                    "metric_badge": "AD LEAK",
                },
                {
                    "label": "PROBLEM",
                    "on_screen_text": "4.2s Slow Mobile Load",
                    "subtitle_tanglish": "Mobile-la page open aaga 4 seconds aachuna, paadhi buyers Back button press panniduvanga.",
                    "voiceover_phonetic": "Mobile-ல page open ஆக 4 seconds ஆச்சுன்னா, பாதி buyers Back button அழுத்திடுவாங்க.",
                    "visual_cue": "Waterfall timer counting 0.0s -> 4.2s with bounce bar",
                    "metric_badge": "4.2s LAG",
                },
                {
                    "label": "SOLUTION",
                    "on_screen_text": "Compress + Defer + Screen-1 CTA",
                    "subtitle_tanglish": "Heavy images compress panni, extra scripts-a delay panni, clear CTA first screen-la vainga.",
                    "voiceover_phonetic": "Heavy images compress பண்ணி, extra scripts delay பண்ணி, clear CTA first screen-ல வைங்க.",
                    "visual_cue": "Clean sub-second mobile wireframe loaded",
                    "metric_badge": "< 1s GOAL",
                },
                {
                    "label": "CTA",
                    "on_screen_text": "Save & DM 'AUDIT'",
                    "subtitle_tanglish": "Unga website speed-a test pannanuma? Indha Reel-a save panni DM 'AUDIT' anuppunga.",
                    "voiceover_phonetic": "உங்க website speed-அ test பண்ணனுமா? இந்த Reel-அ save பண்ணி DM AUDIT அனுப்புங்க.",
                    "visual_cue": "Ostrune brand close card",
                    "metric_badge": "OSTRUNE",
                },
            ]

        caption = (
            f"{hook}\n\n"
            f"{angle}\n\n"
            f"Tamil businesses growth-ku website just online brochure illa — adhuvum unga best salesperson.\n"
            f"1. Mobile 4G-la fast-a open aaganum\n"
            f"2. First 3 seconds-la offer puriyanum\n"
            f"3. Google & AI search-la clear-a theriyanum\n\n"
            f"{'Verified Ostrune build reference: ' + topic_obj.get('project_url', '') if is_real else 'Educational breakdown for business founders.'}\n\n"
            f"Free website & SEO review venuma? Save this post & DM 'AUDIT' or check ostrune.netlify.app\n\n"
            f"#TamilBusiness #ChennaiStartups #WebDesignIndia #OstruneDigital"
        )
        return {
            "id": topic_obj["id"],
            "format": "reel",
            "reel_style": reel_style,
            "category_num": cat_num,
            "category": cat_name,
            "target_audience": audience,
            "topic": topic,
            "hook": hook,
            "beats": beats,
            "caption": caption,
        }

    if fmt == "carousel":
        slides = [
            {
                "headline": hook if "?" in hook else f"{topic}?",
                "body": angle,
                "visual_direction": "Curiosity cover with Ostrune purple accent and swipe cue",
                "layout": "cover_hook",
            },
            {
                "headline": "Business Owners Face Panra Real Problem",
                "body": "Visitors link click panranga, aana mobile speed illadha karanathala 3 seconds-la exit aaguranga.",
                "visual_direction": "Red warning callout + mobile screen sketch",
                "layout": "problem_card",
            },
            {
                "headline": "Step 1: First Screen Clarity (3-Second Rule)",
                "body": "Neenga enna service thareenga, yaarukku help panreenga, next button enna — ellame scroll pannama theriyanum.",
                "visual_direction": "Wireframe highlight showing Hero Headline + CTA",
                "layout": "step_card",
            },
            {
                "headline": "Step 2: 4G Mobile Speed & Core Web Vitals",
                "body": "Large PNGs-a light WebP-a maathi, unused plugins matrum heavy scripts-a trim pannunga.",
                "visual_direction": "Before vs After load speed bar comparison",
                "layout": "before_after",
            },
            {
                "headline": "Step 3: Google + AI Search Ready (SEO, AEO & GEO)",
                "body": "Clear FAQ answers, local Google Business consistency, matrum clean Schema markup add pannunga.",
                "visual_direction": "Google Search + AI Answer citation diagram",
                "layout": "diagram_card",
            },
            {
                "headline": "Step 4: Easy Inquiry Flow (Zero Friction)",
                "body": "Long 8-field forms-a cut panni simple booking form + one-tap WhatsApp connect kudukka vendum.",
                "visual_direction": "Clean checklist rows",
                "layout": "step_card",
            },
            {
                "headline": "Save This Checklist & Test Your Site Today",
                "body": "Free Website, Speed & SEO/AEO/GEO Audit venuma? ostrune.netlify.app visit pannunga alladhu DM 'AUDIT' anuppunga.",
                "visual_direction": "Purple CTA banner with Ostrune brand mark",
                "layout": "cta_closer",
            },
        ]
        caption = (
            f"{topic}\n\n"
            f"Oru small business-ku website irundhum calls varalaya? Indha 6 slides-a save panni step-by-step check pannunga.\n\n"
            f"Educational breakdown by Ostrune — Web, App & SEO/AEO/GEO studio.\n\n"
            f"Unga site audit link bio-la irukku: ostrune.netlify.app\n\n"
            f"#TamilEntrepreneurs #WebsiteDevelopmentIndia #SEOTamil #DigitalGrowth #OstruneDigital"
        )
        return {
            "id": topic_obj["id"],
            "format": "carousel",
            "category_num": cat_num,
            "category": cat_name,
            "target_audience": audience,
            "topic": topic,
            "slides": slides,
            "caption": caption,
        }

    # single_image
    single_type = topic_obj.get("single_type", "educational_graphic")
    if is_real and proj_name == "VizhiTn":
        eyebrow = "VERIFIED CASE STUDY • VIZHITN.IN"
        headline = "0.7s Load Speed & 99/100 Core Web Vitals"
        subhead = "How Ostrune rebuilt VizhiTn civic news portal for high-traffic mobile readers."
        points = [
            "Clean edge-cached delivery prevents lag during news spikes",
            "Structured Technical SEO & breadcrumb schemas for Google discovery",
            "Mobile-first Tamil/English readable layout at vizhitn.in",
        ]
        design_note = "Verified Ostrune Case Study Badge + Metric Strip"
    elif is_real and proj_name == "Yourchoiceproperties":
        eyebrow = "VERIFIED CASE STUDY • YOURCHOICEPROPERTIES.IN"
        headline = "From Unorganized Calls to Guided Property Tours"
        subhead = "Built by Ostrune for fast property browsing and automated inquiry capture."
        points = [
            "Filterable property catalog built for 4G mobile buyers",
            "Sub-second optimized property galleries with zero lag",
            "Automated tour booking + Local SEO setup at yourchoiceproperties.in",
        ]
        design_note = "Verified Real Estate Build Spotlight"
    else:
        eyebrow = f"{single_type.replace('_', ' ').upper()} • TAMIL FOUNDERS"
        headline = topic
        subhead = angle
        points = [
            "Open your link in 4G mobile data — target under 1.5s first screen",
            "Show clear offer + WhatsApp/Booking action before scrolling",
            "Structure FAQs and local proof so Google & AI recommend you",
        ]
        design_note = "Clean Ostrune Purple/White Checklist Graphic"

    caption = (
        f"{headline}\n\n"
        f"{subhead}\n\n"
        + ("Verified Ostrune client build.\n\n" if is_real else "Practical educational guide for Tamil business owners.\n\n")
        + "Website, E-Commerce, Mobile App, or SEO/AEO/GEO help venuma? DM 'OSTRUNE' or visit ostrune.netlify.app\n\n"
        + "#TamilBusiness #WebDesignChennai #TechnicalSEO #OstruneDigital"
    )
    return {
        "id": topic_obj["id"],
        "format": "single_image",
        "single_type": single_type,
        "category_num": cat_num,
        "category": cat_name,
        "target_audience": audience,
        "topic": topic,
        "single_card": {
            "eyebrow": eyebrow,
            "headline": headline,
            "subhead": subhead,
            "points": points,
            "design_note": design_note,
            "footer_cta": "Save for your website review • ostrune.netlify.app",
        },
        "caption": caption,
    }


def _call_gemini(
    topic_obj: dict[str, Any],
    fmt: str,
    reel_style: str,
    recent_hooks: list[str],
) -> dict[str, Any] | None:
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return None

    if fmt == "reel":
        schema_str = f"""
  "reel_style": "{reel_style}",
  "hook": "Scroll-stopping Tanglish opening hook (8-14 words)",
  "beats": [
    {{
      "label": "HOOK",
      "on_screen_text": "Crisp 3-6 word headline on visual",
      "subtitle_tanglish": "Readable Tanglish spoken sentence (10-16 words)",
      "voiceover_phonetic": "EXACT SAME sentence using Tamil Unicode script for Tamil words + English for tech/business terms",
      "visual_cue": "Scene visual direction",
      "metric_badge": "Short 1-2 word pill"
    }},
    {{ "label": "PROBLEM", "on_screen_text": "...", "subtitle_tanglish": "...", "voiceover_phonetic": "...", "visual_cue": "...", "metric_badge": "..." }},
    {{ "label": "SOLUTION", "on_screen_text": "...", "subtitle_tanglish": "...", "voiceover_phonetic": "...", "visual_cue": "...", "metric_badge": "..." }},
    {{ "label": "CTA", "on_screen_text": "...", "subtitle_tanglish": "...", "voiceover_phonetic": "...", "visual_cue": "...", "metric_badge": "OSTRUNE" }}
  ],"""
    elif fmt == "carousel":
        schema_str = """
  "slides": [
    {"headline": "Slide 1 curiosity hook (6-11 words)", "body": "1 short Tanglish/English sentence", "visual_direction": "...", "layout": "cover_hook"},
    {"headline": "...", "body": "...", "visual_direction": "...", "layout": "problem_card"},
    {"headline": "...", "body": "...", "visual_direction": "...", "layout": "step_card"},
    {"headline": "...", "body": "...", "visual_direction": "...", "layout": "before_after"},
    {"headline": "...", "body": "...", "visual_direction": "...", "layout": "diagram_card"},
    {"headline": "...", "body": "...", "visual_direction": "...", "layout": "step_card"},
    {"headline": "Slide 7 practical takeaway + CTA", "body": "...", "visual_direction": "...", "layout": "cta_closer"}
  ],"""
    else:
        schema_str = f"""
  "single_type": "{topic_obj.get('single_type', 'educational_graphic')}",
  "single_card": {{
    "eyebrow": "SHORT CATEGORY OR CASE TAG",
    "headline": "Bold 6-10 word headline",
    "subhead": "1 crisp explanatory sentence",
    "points": ["Concrete point 1 (max 12 words)", "Concrete point 2 (max 12 words)", "Concrete point 3 (max 12 words)"],
    "design_note": "Visual direction note",
    "footer_cta": "Save for your website review • ostrune.netlify.app"
  }},"""

    case_rule = (
        f"VERIFIED CLIENT PROJECT: {topic_obj.get('project_name')} ({topic_obj.get('project_url')}). ONLY cite verified facts from FACT BASIS."
        if topic_obj.get("is_real_case_study")
        else "EDUCATIONAL POST ONLY: Do NOT invent any client names, fake case studies, or fake testimonials. Label any example clearly as educational."
    )

    prompt = f"""You are the creative director & Tamil growth strategist for Ostrune Digital Agency (https://ostrune.netlify.app/).

TOPIC ID: {topic_obj['id']}
CATEGORY #{topic_obj['category_num']}: {topic_obj['category']}
TARGET AUDIENCE: {topic_obj['target_audience']}
TOPIC: {topic_obj['topic']}
TANGLISH HOOK SEED: {topic_obj.get('tanglish_hook', '')}
CORE ANGLE: {topic_obj['core_angle']}
FACT BASIS: {topic_obj.get('fact_basis', '')}
ACCURACY CONSTRAINT: {case_rule}
AVOID REPEATING RECENT HOOKS: {json.dumps(recent_hooks[-6:])}

LANGUAGE & BRAND RULES:
1. Target Tamil business owners, startups, and e-commerce founders using natural SMART TANGLISH:
   - Spoken Tanglish hooks & subtitles (Roman script Tamil + English tech words like website, speed, leads, SEO, AEO, GEO, WhatsApp).
   - For Reels ONLY, every beat MUST include BOTH `subtitle_tanglish` (Roman Tanglish for subtitles) AND `voiceover_phonetic` (Tamil Unicode script for Tamil words + English words, so Tamil+English TTS pronounces every word cleanly!). Always spell the brand cleanly as "Ostrune" and website as "ostrune.netlify.app" (never phonetic spellings like ostaaroon). Keep each beat tight (9-15 words) so total Reel voiceover across all 4 beats is 36 to 68 words (fits cleanly in 20-32 seconds).
   - Carousel slides (6-8 slides) & single-image cards: crisp Tanglish hooks paired with clean plain-English / simple Tanglish bullets so the design stays modern, minimal, and readable.
2. STRICT ACCURACY: Never invent client results, testimonials, or percentages not in FACT BASIS. Never promise "guaranteed #1 on Google" or "viral".
3. ZERO AI CLICHÉS: elevate, seamless, unleash, next-gen, game-changer, revolutionary, delve, tapestry, supercharge, cutting-edge.
4. Caption: Plain text (no **bold** markdown), strong Tanglish hook, useful takeaways, clear CTA mentioning ostrune.netlify.app or DM 'AUDIT', and 3 to 5 relevant Tamil/agency hashtags (#TamilBusiness #WebDesignIndia etc.).

Return ONLY valid JSON:
{{
  "id": "{topic_obj['id']}",
  "format": "{fmt}",
  "category_num": {topic_obj['category_num']},
  "category": "{topic_obj['category']}",
  "target_audience": "{topic_obj['target_audience']}",
  "topic": "{topic_obj['topic']}",{schema_str}
  "caption": "..."
}}"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.65, "responseMimeType": "application/json"},
    }
    try:
        resp = requests.post(url, json=payload, timeout=30)
        if not resp.ok:
            print(f"[WARN] Gemini HTTP {resp.status_code}: {resp.text[:160]}")
            return None
        raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        raw = re.sub(r"^```json\s*|\s*```$", "", raw)
        return json.loads(raw)
    except Exception as exc:
        print(f"[WARN] Gemini generation error: {exc}")
        return None


def generate_content_packet(
    topic_obj: dict[str, Any],
    fmt: str,
    reel_style: str = "teardown",
    recent_hooks: list[str] | None = None,
) -> dict[str, Any]:
    recent = recent_hooks or []
    for attempt in range(1, 4):
        cand = _call_gemini(topic_obj, fmt, reel_style, recent)
        if cand:
            ok, errs = validate_packet(cand, topic_obj, fmt)
            if ok:
                print(f"[QA PASS] {topic_obj['id']} ({fmt}/{reel_style}) via Gemini (attempt {attempt})")
                return cand
            print(f"[QA RETRY {attempt}] {errs}")

    print(f"[FALLBACK] Deterministic Tanglish packet for {topic_obj['id']} ({fmt}/{reel_style})")
    fb = _offline_fallback(topic_obj, fmt, style_override=reel_style)
    ok, errs = validate_packet(fb, topic_obj, fmt)
    if not ok:
        raise RuntimeError(f"Offline fallback validation failed: {errs}")
    return fb
