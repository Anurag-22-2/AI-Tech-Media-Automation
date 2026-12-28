import os
import time
import requests


def instagram_reel():
    token = os.getenv("META_ACCESS_TOKEN")
    account = os.getenv("INSTAGRAM_ACCOUNT_ID")
    media = os.getenv("PUBLIC_MEDIA_URL")
    if not all([token, account, media]) or not media.startswith("https://"):
        raise RuntimeError("Instagram requires token, professional account ID and public HTTPS media URL.")
    version = os.getenv("META_GRAPH_VERSION", "v23.0")
    base = f"https://graph.facebook.com/{version}/{account}"
    response = requests.post(
        base + "/media",
        data={
            "media_type": "REELS",
            "video_url": media,
            "caption": "AI Tech Hindi | Practical AI tips #AI #HindiTech",
            "access_token": token
        },
        timeout=60
    )
    response.raise_for_status()
    creation_id = response.json()["id"]
    for _ in range(30):
        status = requests.get(
            f"https://graph.facebook.com/{version}/{creation_id}",
            params={"fields": "status_code", "access_token": token},
            timeout=30
        )
        status.raise_for_status()
        if status.json().get("status_code") == "FINISHED":
            break
        time.sleep(10)
    else:
        raise RuntimeError("Instagram video processing timed out.")
    published = requests.post(
        base + "/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=60
    )
    published.raise_for_status()
    return published.json()


def facebook_video(path):
    token = os.getenv("META_ACCESS_TOKEN")
    page = os.getenv("FACEBOOK_PAGE_ID")
    if not token or not page:
        raise RuntimeError("Facebook Page token and ID required.")
    url = f"https://graph-video.facebook.com/{os.getenv('META_GRAPH_VERSION', 'v23.0')}/{page}/videos"
    with open(path, "rb") as file:
        response = requests.post(
            url,
            data={"description": "AI Tech Hindi #AI #HindiTech", "access_token": token},
            files={"source": file},
            timeout=300
        )
    response.raise_for_status()
    return response.json()
