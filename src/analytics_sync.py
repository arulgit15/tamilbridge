"""
Weekly Meta Insights Sync for Ostrune Instagram & Facebook Page.
Fetches recent IG media metrics cleanly and optionally forwards to APPS_SCRIPT_WEBHOOK_URL.
"""

import json
import os
import requests

GRAPH_BASE = "https://graph.facebook.com/v21.0"


def main() -> None:
    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    ig_id = os.environ.get("INSTAGRAM_ACCOUNT_ID", "").strip()
    if not token or not ig_id:
        print("[SKIP] META_ACCESS_TOKEN or INSTAGRAM_ACCOUNT_ID not configured.")
        return

    resp = requests.get(
        f"{GRAPH_BASE}/{ig_id}/media",
        params={
            "fields": "id,caption,media_type,timestamp,like_count,comments_count,permalink",
            "limit": 12,
            "access_token": token,
        },
        timeout=30,
    )
    if not resp.ok:
        print(f"[WARN] Could not fetch IG media insights ({resp.status_code}): {resp.text[:200]}")
        return

    items = resp.json().get("data", [])
    print(f"[ANALYTICS] Synced {len(items)} recent Ostrune IG post(s).")
    for item in items[:5]:
        print(
            f"  - {item.get('media_type')} | likes={item.get('like_count', 0)} "
            f"| comments={item.get('comments_count', 0)} | {item.get('permalink', '')}"
        )

    webhook = os.environ.get("APPS_SCRIPT_WEBHOOK_URL", "").strip()
    if webhook:
        try:
            requests.post(webhook, json={"event": "ostrune_ig_weekly_sync", "items": items}, timeout=20)
        except Exception as exc:
            print(f"[WARN] Webhook post failed cleanly: {exc}")


if __name__ == "__main__":
    main()
