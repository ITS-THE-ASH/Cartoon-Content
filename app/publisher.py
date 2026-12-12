"""YouTube and Instagram uploaders. Instagram uses temporary user-owned Drive hosting."""
import logging
import os
import time
from pathlib import Path
import requests
from .state_store import load_run, save_platform

log = logging.getLogger(__name__)
GRAPH_VERSION = os.getenv("META_GRAPH_API_VERSION", "v27.0")

def publishing_enabled():
    return os.getenv("ENABLE_PUBLISHING", "false").strip().lower() == "true"

def _google_token(refresh):
    client_id = os.getenv("GOOGLE_CLIENT_ID") or os.getenv("YOUTUBE_CLIENT_ID")
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET") or os.getenv("YOUTUBE_CLIENT_SECRET")
    if not all((client_id, client_secret, refresh)):
        raise RuntimeError("Missing Google OAuth client ID, client secret or refresh token")
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": client_id, "client_secret": client_secret,
        "refresh_token": refresh, "grant_type": "refresh_token",
    }, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]

def _youtube(video_path, title, description):
    refresh = os.getenv("YOUTUBE_REFRESH_TOKEN")
    if not refresh:
        return {"status":"skipped","platform":"youtube","reason":"YOUTUBE_REFRESH_TOKEN missing"}
    token = _google_token(refresh)
    privacy = os.getenv("YOUTUBE_PRIVACY_STATUS", "private").lower()
    if privacy not in ("private","unlisted","public"):
        privacy = "private"
    size = os.path.getsize(video_path)
    metadata = {
        "snippet": {"title":title[:100], "description":(description+"\n\n#Shorts #CartoonStories")[:5000],
                    "categoryId":"1","tags":["cartoon","shorts","animated stories","original story"]},
        "status": {"privacyStatus":privacy,"selfDeclaredMadeForKids":True},
    }
    init = requests.post("https://www.googleapis.com/upload/youtube/v3/videos",
        params={"uploadType":"resumable","part":"snippet,status","notifySubscribers":"false"},
        headers={"Authorization":f"Bearer {token}","Content-Type":"application/json; charset=UTF-8",
                 "X-Upload-Content-Type":"video/mp4","X-Upload-Content-Length":str(size)},
        json=metadata,timeout=60)
    init.raise_for_status()
    upload_url = init.headers.get("Location")
    if not upload_url:
        raise RuntimeError("YouTube did not return a resumable upload URL")
    with open(video_path,"rb") as source:
        uploaded = requests.put(upload_url,data=source,
            headers={"Content-Type":"video/mp4","Content-Length":str(size)},timeout=900)
    uploaded.raise_for_status()
    return {"status":"published","platform":"youtube","video_id":uploaded.json().get("id"),"privacy":privacy}

def _drive_public_video_url(video_path):
    refresh = os.getenv("DRIVE_REFRESH_TOKEN")
    if not refresh:
        raise RuntimeError("DRIVE_REFRESH_TOKEN missing; authorize Google Drive API with drive.file scope")
    token = _google_token(refresh)
    name = Path(video_path).name
    meta = {"name":name,"mimeType":"video/mp4"}
    folder = os.getenv("DRIVE_FOLDER_ID")
    if folder:
        meta["parents"] = [folder]
    with open(video_path,"rb") as source:
        up = requests.post("https://www.googleapis.com/upload/drive/v3/files",
            params={"uploadType":"multipart","fields":"id,name,mimeType"},
            headers={"Authorization":f"Bearer {token}"},
            files={"metadata":(None,__import__("json").dumps(meta),"application/json; charset=UTF-8"),
                   "media":(name,source,"video/mp4")},timeout=900)
    up.raise_for_status()
    file_id = up.json()["id"]
    try:
        permission = requests.post(
            f"https://www.googleapis.com/drive/v3/files/{file_id}/permissions",
            params={"fields":"id"},headers={"Authorization":f"Bearer {token}"},
            json={"type":"anyone","role":"reader"},timeout=60)
        permission.raise_for_status()
    except Exception:
        requests.delete(f"https://www.googleapis.com/drive/v3/files/{file_id}",
                        headers={"Authorization":f"Bearer {token}"},timeout=60)
        raise
    return f"https://drive.google.com/uc?export=download&id={file_id}", file_id

def _delete_drive_file(file_id):
    refresh = os.getenv("DRIVE_REFRESH_TOKEN")
    if not refresh:
        return
    token = _google_token(refresh)
    r = requests.delete(f"https://www.googleapis.com/drive/v3/files/{file_id}",
                        headers={"Authorization":f"Bearer {token}"},timeout=60)
    if r.status_code not in (200,204,404):
        r.raise_for_status()

def _instagram(video_path, caption):
    ig_user = os.getenv("INSTAGRAM_USER_ID")
    access = os.getenv("INSTAGRAM_ACCESS_TOKEN")
    if not ig_user or not access:
        return {"status":"skipped","platform":"instagram","reason":"Instagram secrets missing"}
    video_url, drive_id = _drive_public_video_url(video_path)
    graph = f"https://graph.facebook.com/{GRAPH_VERSION}"
    finished = False
    try:
        create = requests.post(f"{graph}/{ig_user}/media",data={
            "media_type":"REELS","video_url":video_url,"caption":caption[:2200],
            "share_to_feed":"true","access_token":access},timeout=90)
        create.raise_for_status()
        container = create.json().get("id")
        if not container:
            raise RuntimeError(f"Meta did not return a container ID: {create.text[:500]}")
        status = ""
        for _ in range(36):
            r = requests.get(f"{graph}/{container}",
                params={"fields":"status_code,status","access_token":access},timeout=60)
            r.raise_for_status()
            data = r.json()
            status = data.get("status_code","")
            if status == "FINISHED":
                finished = True
                break
            if status in ("ERROR","EXPIRED"):
                raise RuntimeError(f"Instagram processing failed: {data}")
            time.sleep(10)
        if not finished:
            raise TimeoutError(f"Instagram processing timed out: {status}; Drive source retained")
        publish = requests.post(f"{graph}/{ig_user}/media_publish",
            data={"creation_id":container,"access_token":access},timeout=90)
        publish.raise_for_status()
        return {"status":"published","platform":"instagram","media_id":publish.json().get("id")}
    finally:
        # Meta has ingested the MP4 after FINISHED. If it timed out, keep the source for retry.
        if finished:
            try:
                _delete_drive_file(drive_id)
            except Exception as exc:
                log.warning("Could not delete temporary Drive file %s: %s",drive_id,exc)

def publish_both(video_path, story, run_id):
    if not publishing_enabled():
        return [{"status":"skipped","reason":"Global ENABLE_PUBLISHING is not true"}]
    prior = load_run(run_id)
    caption = story.get("title","") + "\n" + story.get("description","") + "\n#CartoonStories #Reels #Shorts"
    targets = [
        ("youtube", os.getenv("ENABLE_YOUTUBE_PUBLISHING", "false").lower() == "true",
         lambda:_youtube(video_path,story.get("title","Cartoon Story"),story.get("description",""))),
        ("instagram", os.getenv("ENABLE_INSTAGRAM_PUBLISHING", "false").lower() == "true",
         lambda:_instagram(video_path,caption)),
    ]
    results = []
    for platform, enabled, action in targets:
        if not enabled:
            results.append({"status":"skipped","platform":platform,
                            "reason":f"ENABLE_{platform.upper()}_PUBLISHING is not true"})
            continue
        if prior.get(platform,{}).get("status") == "published":
            results.append({"status":"already_published","platform":platform,
                            "remote_id":prior[platform].get("remote_id")})
            continue
        try:
            result = action()
            results.append(result)
            save_platform(run_id,platform,result)
        except Exception as exc:
            results.append({"status":"error","platform":platform,"reason":str(exc)[:900]})
    return results
