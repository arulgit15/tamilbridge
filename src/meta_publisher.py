"""
Official Meta Graph API v21.0 + GitHub Pages Media CDN Publisher for Ostrune.
Publishes Reels, 6-8 Slide Carousels, and Single-Image posts to Instagram + Facebook Page.
"""

from datetime import date, timedelta
import os
import shutil
import subprocess
import tempfile
import time
import requests

GRAPH_VERSION = "v21.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"


def _gh_pages_base_url(repo_slug: str) -> str:
    owner, repo = repo_slug.split("/", 1)
    if repo.lower() == f"{owner.lower()}.github.io":
        return f"https://{owner}.github.io"
    return f"https://{owner}.github.io/{repo}"


def _wait_for_public_url(url: str, timeout_sec: int = 240) -> None:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            r = requests.head(url, allow_redirects=True, timeout=15)
            if r.status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(5)
    raise TimeoutError(f"GitHub Pages did not serve {url} within {timeout_sec}s.")


def upload_to_github_pages(
    files: list[tuple[str, str]],
    slug: str,
    retention_days: int = 14,
) -> list[str]:
    repo_slug = os.environ.get("GITHUB_REPOSITORY", "").strip()
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not repo_slug or "/" not in repo_slug:
        raise RuntimeError("GITHUB_REPOSITORY is required for GitHub Pages media hosting.")

    remote_url = (
        f"https://x-access-token:{token}@github.com/{repo_slug}.git"
        if token
        else f"https://github.com/{repo_slug}.git"
    )

    tmp_dir = tempfile.mkdtemp(prefix="ost_ghpages_")
    try:
        clone = subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", "gh-pages", remote_url, tmp_dir],
            capture_output=True,
            text=True,
        )
        if clone.returncode != 0:
            subprocess.run(["git", "init", "-b", "gh-pages", tmp_dir], check=True)
            subprocess.run(["git", "-C", tmp_dir, "remote", "add", "origin", remote_url], check=True)

        subprocess.run(["git", "-C", tmp_dir, "config", "user.name", "ostrune-bot"], check=True)
        subprocess.run(["git", "-C", tmp_dir, "config", "user.email", "ostrune.online@gmail.com"], check=True)

        media_root = os.path.join(tmp_dir, "media")
        os.makedirs(media_root, exist_ok=True)
        with open(os.path.join(tmp_dir, ".nojekyll"), "w", encoding="utf-8") as nf:
            nf.write("")

        cutoff = date.today() - timedelta(days=retention_days)
        for entry in os.listdir(media_root):
            entry_path = os.path.join(media_root, entry)
            if os.path.isdir(entry_path) and len(entry) >= 10:
                try:
                    if date.fromisoformat(entry[:10]) < cutoff:
                        shutil.rmtree(entry_path, ignore_errors=True)
                except ValueError:
                    pass

        target_dir = os.path.join(media_root, slug)
        os.makedirs(target_dir, exist_ok=True)
        base_url = _gh_pages_base_url(repo_slug)
        urls: list[str] = []
        for local_path, fname in files:
            shutil.copy2(local_path, os.path.join(target_dir, fname))
            urls.append(f"{base_url}/media/{slug}/{fname}")

        subprocess.run(["git", "-C", tmp_dir, "add", "-A"], check=True)
        diff = subprocess.run(["git", "-C", tmp_dir, "status", "--porcelain"], capture_output=True, text=True)
        if diff.stdout.strip():
            subprocess.run(["git", "-C", tmp_dir, "commit", "-m", f"Host media {slug}"], check=True)
            subprocess.run(["git", "-C", tmp_dir, "push", "origin", "gh-pages"], check=True)

        for url in urls:
            _wait_for_public_url(url)
        return urls
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _meta_post(url: str, data: dict, max_retries: int = 3) -> requests.Response:
    last_resp = None
    for attempt in range(1, max_retries + 1):
        resp = requests.post(url, data=data, timeout=60)
        last_resp = resp
        if resp.status_code not in (500, 502, 503):
            return resp
        if attempt < max_retries:
            time.sleep(4 * attempt)
    assert last_resp is not None
    return last_resp


def _poll_ig_container(creation_id: str, token: str, timeout_sec: int = 240) -> None:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        r = requests.get(
            f"{GRAPH_BASE}/{creation_id}",
            params={"fields": "status_code,status", "access_token": token},
            timeout=20,
        )
        if r.ok:
            st = r.json().get("status_code")
            if st == "FINISHED":
                return
            if st == "ERROR":
                raise RuntimeError(f"IG container failed: {r.text}")
        time.sleep(5)
    raise TimeoutError(f"IG container {creation_id} did not finish within {timeout_sec}s")


def publish_reel(video_url: str, caption: str) -> dict[str, str]:
    token = os.environ["META_ACCESS_TOKEN"]
    ig_id = os.environ["INSTAGRAM_ACCOUNT_ID"]
    page_id = os.environ["FACEBOOK_PAGE_ID"]

    ig_create = _meta_post(
        f"{GRAPH_BASE}/{ig_id}/media",
        {"media_type": "REELS", "video_url": video_url, "caption": caption, "share_to_feed": "true", "access_token": token},
    )
    ig_create.raise_for_status()
    creation_id = ig_create.json()["id"]
    _poll_ig_container(creation_id, token)

    ig_pub = _meta_post(
        f"{GRAPH_BASE}/{ig_id}/media_publish",
        {"creation_id": creation_id, "access_token": token},
    )
    ig_pub.raise_for_status()
    ig_media_id = ig_pub.json()["id"]

    fb_id, fb_url = "", ""
    fb_pub = requests.post(
        f"{GRAPH_BASE}/{page_id}/videos",
        data={"file_url": video_url, "description": caption, "access_token": token},
        timeout=60,
    )
    if fb_pub.ok:
        fb_id = fb_pub.json().get("id", "")
        fb_url = f"https://www.facebook.com/{fb_id}"
    else:
        print(f"[WARN] FB Page video publish failed ({fb_pub.status_code}): {fb_pub.text[:160]}")

    return {
        "ig_post_id": ig_media_id,
        "ig_post_url": f"https://www.instagram.com/reel/{ig_media_id}/",
        "fb_post_id": fb_id,
        "fb_post_url": fb_url,
    }


def publish_carousel(image_urls: list[str], caption: str) -> dict[str, str]:
    token = os.environ["META_ACCESS_TOKEN"]
    ig_id = os.environ["INSTAGRAM_ACCOUNT_ID"]
    page_id = os.environ["FACEBOOK_PAGE_ID"]

    children_ids: list[str] = []
    for url in image_urls:
        c = _meta_post(f"{GRAPH_BASE}/{ig_id}/media", {"image_url": url, "is_carousel_item": "true", "access_token": token})
        c.raise_for_status()
        children_ids.append(c.json()["id"])

    parent = _meta_post(
        f"{GRAPH_BASE}/{ig_id}/media",
        {"media_type": "CAROUSEL", "children": ",".join(children_ids), "caption": caption, "access_token": token},
    )
    parent.raise_for_status()
    parent_id = parent.json()["id"]
    _poll_ig_container(parent_id, token)

    ig_pub = _meta_post(f"{GRAPH_BASE}/{ig_id}/media_publish", {"creation_id": parent_id, "access_token": token})
    ig_pub.raise_for_status()
    ig_media_id = ig_pub.json()["id"]

    fb_id, fb_url = "", ""
    attached = []
    fb_ok = True
    for url in image_urls:
        p = requests.post(f"{GRAPH_BASE}/{page_id}/photos", data={"url": url, "published": "false", "access_token": token}, timeout=60)
        if not p.ok:
            fb_ok = False
            break
        attached.append({"media_fbid": p.json()["id"]})

    if fb_ok and attached:
        fb_feed = requests.post(
            f"{GRAPH_BASE}/{page_id}/feed",
            json={"message": caption, "attached_media": attached, "access_token": token},
            timeout=60,
        )
        if fb_feed.ok:
            fb_id = fb_feed.json().get("id", "")
            fb_url = f"https://www.facebook.com/{fb_id}"

    return {
        "ig_post_id": ig_media_id,
        "ig_post_url": f"https://www.instagram.com/p/{ig_media_id}/",
        "fb_post_id": fb_id,
        "fb_post_url": fb_url,
    }


def publish_single_image(image_url: str, caption: str) -> dict[str, str]:
    token = os.environ["META_ACCESS_TOKEN"]
    ig_id = os.environ["INSTAGRAM_ACCOUNT_ID"]
    page_id = os.environ["FACEBOOK_PAGE_ID"]

    c = _meta_post(f"{GRAPH_BASE}/{ig_id}/media", {"image_url": image_url, "caption": caption, "access_token": token})
    c.raise_for_status()
    creation_id = c.json()["id"]
    _poll_ig_container(creation_id, token)

    ig_pub = _meta_post(f"{GRAPH_BASE}/{ig_id}/media_publish", {"creation_id": creation_id, "access_token": token})
    ig_pub.raise_for_status()
    ig_media_id = ig_pub.json()["id"]

    fb_id, fb_url = "", ""
    fb_pub = requests.post(
        f"{GRAPH_BASE}/{page_id}/photos",
        data={"url": image_url, "caption": caption, "access_token": token},
        timeout=60,
    )
    if fb_pub.ok:
        fb_id = fb_pub.json().get("id", "")
        fb_url = f"https://www.facebook.com/{fb_id}"

    return {
        "ig_post_id": ig_media_id,
        "ig_post_url": f"https://www.instagram.com/p/{ig_media_id}/",
        "fb_post_id": fb_id,
        "fb_post_url": fb_url,
    }
