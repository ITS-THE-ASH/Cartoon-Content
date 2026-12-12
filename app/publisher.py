"""Official API upload helpers. Publishing is disabled unless explicitly enabled."""
import os
import time
import requests

def publishing_enabled():
    return os.getenv("ENABLE_PUBLISHING", "false").strip().lower() == "true"

def publish_youtube(video_path: str, title: str, description: str):
    required = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        return {"status": "skipped", "platform": "youtube", "reason": "Missing secrets: " + ", ".join(missing)}

    token_resp = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": os.environ["YOUTUBE_CLIENT_ID"],
            "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
            "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"],
            "grant_type": "refresh_token",
        }, timeout=60
    )
    token_resp.raise_for_status()
    access_token = token_resp.json()["access_token"]
    privacy = os.getenv("YOUTUBE_PRIVACY_STATUS", "private").lower()
    if privacy not in ("private", "unlisted", "public"):
        privacy = "private"

    metadata = {
        "snippet": {
            "title": title[:100],
            "description": (description + "\n\n#Shorts #CartoonStories")[:5000],
            "categoryId": "1",
            "tags": ["cartoon", "shorts", "kids stories", "animated stories"]
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": True
        }
    }
    init = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos",
        params={"uploadType": "resumable", "part": "snippet,status", "notifySubscribers": "false"},
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/mp4",
            "X-Upload-Content-Length": str(os.path.getsize(video_path)),
        },
        json=metadata, timeout=60
    )
    init.raise_for_status()
    upload_url = init.headers.get("Location")
    if not upload_url:
        raise RuntimeError("YouTube did not return a resumable upload URL.")
    with open(video_path, "rb") as video:
        uploaded = requests.put(
            upload_url, data=video,
            headers={"Content-Type": "video/mp4", "Content-Length": str(os.path.getsize(video_path))},
            timeout=900
        )
    uploaded.raise_for_status()
    result = uploaded.json()
    return {"status": "published", "platform": "youtube", "video_id": result.get("id"), "privacy": privacy}

def publish_instagram(video_path: str, caption: str):
    ig_user = os.getenv("INSTAGRAM_USER_ID")
    token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
    if not ig_user or not token:
        return {"status": "skipped", "platform": "instagram", "reason": "Instagram secrets missing"}
    version = os.getenv("META_GRAPH_API_VERSION", "v26.0")
    graph = f"https://graph.facebook.com/{version}"

    # Resumable local-file upload is available for supported Facebook Login for Business app configurations.
    create = requests.post(
        f"{graph}/{ig_user}/media",
        data={"media_type": "REELS", "upload_type": "resumable", "share_to_feed": "true",
              "caption": caption[:2200], "access_token": token},
        timeout=60
    )
    create.raise_for_status()
    data = create.json()
    container_id = data.get("id")
    upload_uri = data.get("uri") or data.get("upload_uri") or f"https://rupload.facebook.com/ig-api-upload/{version}/{container_id}"
    if not container_id:
        raise RuntimeError(f"Meta did not return a media container ID: {data}")

    size = os.path.getsize(video_path)
    with open(video_path, "rb") as video:
        upload = requests.post(
            upload_uri,
            data=video,
            headers={"Authorization": f"OAuth {token}", "offset": "0",
                     "file_size": str(size), "Content-Type": "video/mp4"},
            timeout=900
        )
    upload.raise_for_status()
    if upload.headers.get("Content-Type", "").startswith("application/json"):
        upload_data = upload.json()
        if upload_data.get("success") is False or upload_data.get("debug_info"):
            raise RuntimeError(f"Instagram upload failed: {upload_data}")

    status_url = f"{graph}/{container_id}"
    state = None
    for _ in range(5):
        check = requests.get(status_url, params={"fields": "status_code", "access_token": token}, timeout=60)
        check.raise_for_status()
        state = check.json().get("status_code")
        if state == "FINISHED":
            break
        if state in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram container processing failed: {state}")
        time.sleep(60)
    if state != "FINISHED":
        raise TimeoutError(f"Instagram processing did not finish; last state was {state}")

    publish = requests.post(
        f"{graph}/{ig_user}/media_publish",
        data={"creation_id": container_id, "access_token": token},
        timeout=60
    )
    publish.raise_for_status()
    return {"status": "published", "platform": "instagram", "media_id": publish.json().get("id")}

def publish_both(video_path: str, story: dict):
    if not publishing_enabled():
        return [{"status": "skipped", "reason": "ENABLE_PUBLISHING is not true"}]
    caption = story.get("title", "") + "\n" + story.get("description", "") + "\n#CartoonStories #Reels #Shorts"
    results = []
    for platform, action in (
        ("youtube", lambda: publish_youtube(video_path, story.get("title", "Cartoon Story"), story.get("description", ""))),
        ("instagram", lambda: publish_instagram(video_path, caption)),
    ):
        try:
            results.append(action())
        except Exception as exc:
            results.append({"status": "error", "platform": platform, "reason": str(exc)[:900]})
    return results
