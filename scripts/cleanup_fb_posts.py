"""
One-time Facebook Page post cleanup helper (Meta Graph API v21.0).
Note: Meta's Instagram Graph API blocks third-party deletion of published IG media,
so old Instagram posts/reels must be archived in the IG app / Meta Business Suite.
Facebook Page posts CAN be removed via DELETE /{page-post-id} when run with confirm=true.
"""

import argparse
import os
import requests

GRAPH_BASE = "https://graph.facebook.com/v21.0"


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean up old Facebook Page posts")
    parser.add_argument("--confirm", action="store_true", help="Actually delete posts (default: dry list only)")
    parser.add_argument("--limit", type=int, default=100, help="Max posts to scan")
    args = parser.parse_args()

    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    page_id = os.environ.get("FACEBOOK_PAGE_ID", "").strip()
    if not token or not page_id:
        raise SystemExit("META_ACCESS_TOKEN and FACEBOOK_PAGE_ID env vars are required.")

    url = f"{GRAPH_BASE}/{page_id}/published_posts"
    params = {"fields": "id,message,created_time", "limit": min(args.limit, 100), "access_token": token}
    posts: list[dict] = []

    while url and len(posts) < args.limit:
        resp = requests.get(url, params=params, timeout=30)
        if not resp.ok:
            raise SystemExit(f"Failed listing Page posts ({resp.status_code}): {resp.text[:300]}")
        data = resp.json()
        posts.extend(data.get("data", []))
        url = (data.get("paging") or {}).get("next")
        params = {}

    print(f"Found {len(posts)} Facebook Page post(s) on {page_id}.")
    deleted = 0
    for p in posts:
        pid = p["id"]
        preview = (p.get("message") or "<media/no-caption>").replace("\n", " ")[:60]
        if not args.confirm:
            print(f"[DRY LIST] {pid} ({p.get('created_time','')}) -> {preview}")
            continue
        del_resp = requests.delete(f"{GRAPH_BASE}/{pid}", params={"access_token": token}, timeout=20)
        if del_resp.ok:
            deleted += 1
            print(f"[DELETED] {pid} -> {preview}")
        else:
            print(f"[SKIP/FAIL] {pid} ({del_resp.status_code}): {del_resp.text[:160]}")

    if args.confirm:
        print(f"Cleanup complete: deleted {deleted}/{len(posts)} Page post(s).")
    else:
        print("Dry list complete. Pass --confirm to delete listed Facebook Page posts.")


if __name__ == "__main__":
    main()
