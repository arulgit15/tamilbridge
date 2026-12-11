"""
Daily Meta Insights Sync for TamilBridge (Zero-DB Architecture).
Pulls IG & FB account growth, per-post views/reach/saves/shares/comments,
aggregates by language tag in caption/lesson ID, and pushes snapshot to Google Apps Script.
"""

from datetime import date
import os
import re
import requests


GRAPH_BASE = "https://graph.facebook.com/v21.0"
LANG_CODES = ["en", "ms", "fr", "de", "ja", "ko", "si"]


def fetch_ig_account_summary(ig_id: str, token: str) -> dict:
    r = requests.get(
        f"{GRAPH_BASE}/{ig_id}",
        params={"fields": "username,followers_count,media_count", "access_token": token},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()


def fetch_fb_page_summary(page_id: str, token: str) -> dict:
    if not page_id:
        return {}
    r = requests.get(
        f"{GRAPH_BASE}/{page_id}",
        params={"fields": "name,followers_count", "access_token": token},
        timeout=30,
    )
    return r.json() if r.status_code == 200 else {}


def fetch_ig_demographics(ig_id: str, token: str) -> dict:
    """Fetch follower country breakdown (requires >= 100 followers per Meta Graph API)."""
    r = requests.get(
        f"{GRAPH_BASE}/{ig_id}/insights",
        params={
            "metric": "follower_demographics",
            "period": "lifetime",
            "metric_type": "total_value",
            "breakdown": "country",
            "access_token": token,
        },
        timeout=30,
    )
    return r.json() if r.status_code == 200 else {}


def _detect_caption_language(caption: str) -> str:
    lower = caption.lower()
    if "#belajarbahasatamil" in lower or "bahasa melayu" in lower:
        return "ms"
    if "#apprendreletamoul" in lower or "tamoul" in lower:
        return "fr"
    if "#tamillernen" in lower or "gesprochenes tamil" in lower:
        return "de"
    if re.search(r"[\u3040-\u30FF]", caption):
        return "ja"
    if re.search(r"[\uAC00-\uD7AF]", caption):
        return "ko"
    if re.search(r"[\u0D80-\u0DFF]", caption):
        return "si"
    return "en"


def fetch_recent_media_insights(ig_id: str, token: str, limit: int = 35) -> list[dict]:
    media_resp = requests.get(
        f"{GRAPH_BASE}/{ig_id}/media",
        params={"fields": "id,media_type,caption,permalink,timestamp", "limit": limit, "access_token": token},
        timeout=30,
    )
    media_resp.raise_for_status()
    items = media_resp.json().get("data", [])

    enriched: list[dict] = []
    for m in items:
        mid = m["id"]
        ins = requests.get(
            f"{GRAPH_BASE}/{mid}/insights",
            params={"metric": "reach,saved,shares,comments,views", "access_token": token},
            timeout=30,
        )
        metrics = {}
        if ins.status_code == 200:
            for row in ins.json().get("data", []):
                vals = row.get("values") or [{}]
                metrics[row["name"]] = vals[0].get("value", 0)
        lang = _detect_caption_language(str(m.get("caption", "")))
        enriched.append({**m, "lang": lang, "metrics": metrics})
    return enriched


def main() -> None:
    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    ig_id = os.environ.get("INSTAGRAM_ACCOUNT_ID", "").strip()
    page_id = os.environ.get("FACEBOOK_PAGE_ID", "").strip()

    if not token or not ig_id:
        print("[INFO] Meta credentials not configured yet. Skipping live analytics sync.")
        return

    acct = fetch_ig_account_summary(ig_id, token)
    fb_acct = fetch_fb_page_summary(page_id, token)
    media_list = fetch_recent_media_insights(ig_id, token)
    demographics = fetch_ig_demographics(ig_id, token)

    total_views = sum(m["metrics"].get("views", 0) for m in media_list)
    total_reach = sum(m["metrics"].get("reach", 0) for m in media_list)
    total_saves = sum(m["metrics"].get("saved", 0) for m in media_list)
    total_shares = sum(m["metrics"].get("shares", 0) for m in media_list)

    lang_agg = {
        code: {"language_code": code, "posts": 0, "views": 0, "reach": 0, "saves": 0, "shares": 0, "comments": 0}
        for code in LANG_CODES
    }
    for m in media_list:
        bucket = lang_agg[m["lang"]]
        bucket["posts"] += 1
        bucket["views"] += m["metrics"].get("views", 0)
        bucket["reach"] += m["metrics"].get("reach", 0)
        bucket["saves"] += m["metrics"].get("saved", 0)
        bucket["shares"] += m["metrics"].get("shares", 0)
        bucket["comments"] += m["metrics"].get("comments", 0)

    print(
        f"[SYNC] @{acct.get('username')} | IG Followers={acct.get('followers_count')} "
        f"| FB Followers={fb_acct.get('followers_count', 0)} | Media={len(media_list)} "
        f"| Views={total_views} | Saves={total_saves} | Shares={total_shares}"
    )

    webhook = os.environ.get("APPS_SCRIPT_WEBHOOK_URL", "").strip()
    if webhook:
        requests.post(
            webhook,
            json={
                "type": "analytics_snapshot",
                "date": str(date.today()),
                "ig_followers": acct.get("followers_count", 0),
                "fb_followers": fb_acct.get("followers_count", 0),
                "posts_synced": len(media_list),
                "total_views": total_views,
                "total_reach": total_reach,
                "total_saves": total_saves,
                "total_shares": total_shares,
                "country_breakdown": demographics,
                "language_breakdown": list(lang_agg.values()),
            },
            timeout=20,
        )


if __name__ == "__main__":
    main()
