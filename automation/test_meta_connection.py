"""
Preflight check for Meta Graph API & Gemini API credentials.
Reads environment variables or local .env.local without printing secrets.
"""

import os
import requests


GRAPH_BASE = "https://graph.facebook.com/v21.0"


def load_local_env() -> None:
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env.local"))
    if not os.path.exists(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main() -> None:
    load_local_env()
    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    page_id = os.environ.get("FACEBOOK_PAGE_ID", "").strip()
    ig_id = os.environ.get("INSTAGRAM_ACCOUNT_ID", "").strip()
    gemini_key = os.environ.get("GOOGLE_API_KEY", "").strip()

    print("=== TAMILBRIDGE PREFLIGHT CHECK ===")
    print(f"GOOGLE_API_KEY configured: {bool(gemini_key)}")

    if not token or not page_id or not ig_id:
        print("[ERROR] Missing META_ACCESS_TOKEN, FACEBOOK_PAGE_ID, or INSTAGRAM_ACCOUNT_ID.")
        return

    fb = requests.get(
        f"{GRAPH_BASE}/{page_id}",
        params={"access_token": token, "fields": "name,id,can_post,followers_count"},
        timeout=20,
    ).json()
    if "error" in fb:
        print(f"[FAIL] Facebook Page: {fb['error'].get('message')}")
    else:
        print(f"[OK] Facebook Page: {fb.get('name')} (can_post={fb.get('can_post')}, followers={fb.get('followers_count')})")

    ig = requests.get(
        f"{GRAPH_BASE}/{ig_id}",
        params={"access_token": token, "fields": "username,name,followers_count,media_count"},
        timeout=20,
    ).json()
    if "error" in ig:
        print(f"[FAIL] Instagram Account: {ig['error'].get('message')}")
    else:
        print(f"[OK] Instagram: @{ig.get('username')} (followers={ig.get('followers_count')}, posts={ig.get('media_count')})")


if __name__ == "__main__":
    main()
