"""Publish the daily card to Instagram.

Instagram only accepts a *public image URL*. Two routes:
- `publish_via_make`: the card is committed to this (public) repo, and Make's Instagram module posts it
  (the webhook receives {date, image_url, caption}). Needs INSTAGRAM_WEBHOOK_URL.
- `publish`: Graph API directly (Business/Creator account); the card goes to a public Supabase Storage bucket.
"""
import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

GRAPH = "https://graph.facebook.com/v21.0"


def _req(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{url.split('?')[0]} -> {e.code}: {e.read().decode(errors='replace')[:300]}") from None


def upload_public(path, name, content_type="image/jpeg"):
    base, key, bucket = os.environ["SUPABASE_URL"].rstrip("/"), os.environ["SUPABASE_SERVICE_KEY"], os.environ.get("SUPABASE_BUCKET", "netanya-news")
    _req(f"{base}/storage/v1/object/{bucket}/{name}", open(path, "rb").read(),
         {"Authorization": f"Bearer {key}", "Content-Type": content_type, "x-upsert": "true"}, "POST")
    return f"{base}/storage/v1/object/public/{bucket}/{name}"


def _post(path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    return _req(f"{GRAPH}/{path}", urllib.parse.urlencode(params).encode(), method="POST")


def publish(image_path, caption, date_str):
    ig = os.environ["IG_USER_ID"]
    url = upload_public(image_path, f"{date_str}.jpg")
    container = _post(f"{ig}/media", image_url=url, caption=caption)["id"]
    for _ in range(15):  # wait for the container to be ready
        st = _req(f"{GRAPH}/{container}?fields=status_code&access_token={os.environ['IG_ACCESS_TOKEN']}")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError("Instagram container processing failed")
        time.sleep(2)
    media_id = _post(f"{ig}/media_publish", creation_id=container)["id"]
    info = _req(f"{GRAPH}/{media_id}?fields=permalink&access_token={os.environ['IG_ACCESS_TOKEN']}")
    return info.get("permalink", "")


def host_in_repo(image_path, day):
    """Commits the card to media/<day>.jpg on main and returns its raw.githubusercontent.com URL (repo must be public)."""
    repo = os.environ["GITHUB_REPOSITORY"]
    dest = f"media/{day}.jpg"
    os.makedirs("media", exist_ok=True)
    shutil.copy(image_path, dest)
    git = lambda *a: subprocess.run(["git", *a], check=True, capture_output=True, text=True)
    git("config", "user.name", "netanya-news-bot")
    git("config", "user.email", "bot@users.noreply.github.com")
    git("add", dest)
    if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode != 0:
        git("commit", "-m", f"media: card {day}")
        for attempt in range(3):
            try:
                git("pull", "--rebase", "--autostash", "origin", "main")
                git("push", "origin", "HEAD:main")
                break
            except subprocess.CalledProcessError as e:
                if attempt == 2:
                    raise RuntimeError(f"could not push the card: {e.stderr[-200:]}") from None
                time.sleep(3)
    url = f"https://raw.githubusercontent.com/{repo}/main/{dest}"
    for _ in range(15):  # the raw URL can lag a few seconds behind the push
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=15) as r:
                if r.status == 200:
                    return url
        except urllib.error.URLError:
            pass
        time.sleep(2)
    raise RuntimeError(f"card is not reachable at {url}")


def publish_via_make(image_path, caption, day):
    url = host_in_repo(image_path, day)
    body = json.dumps({"date": day, "image_url": url, "caption": caption}, ensure_ascii=False).encode()
    req = urllib.request.Request(os.environ["INSTAGRAM_WEBHOOK_URL"], body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return f"נשלח ל-Make (HTTP {r.status}): {url}"
