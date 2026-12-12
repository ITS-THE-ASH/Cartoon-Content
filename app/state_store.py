"""Small GitHub-contents ledger to avoid duplicate posts on workflow reruns."""
import base64
import json
import os
import requests

PATH = "automation/publish-ledger.json"

def _context():
    repo, token = os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_TOKEN")
    if not repo or not token:
        return None
    return repo, token, os.getenv("GITHUB_REF_NAME", "main")

def load_run(run_id: str) -> dict:
    ctx = _context()
    if not ctx:
        return {}
    repo, token, branch = ctx
    r = requests.get(f"https://api.github.com/repos/{repo}/contents/{PATH}",
                     params={"ref": branch},
                     headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                     timeout=30)
    if r.status_code == 404:
        return {}
    r.raise_for_status()
    data = json.loads(base64.b64decode(r.json()["content"]).decode("utf-8"))
    return data.get("runs", {}).get(run_id, {})

def save_platform(run_id: str, platform: str, result: dict):
    if result.get("status") != "published":
        return
    ctx = _context()
    if not ctx:
        return
    repo, token, branch = ctx
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    url = f"https://api.github.com/repos/{repo}/contents/{PATH}"
    for _ in range(3):
        get = requests.get(url, params={"ref": branch}, headers=headers, timeout=30)
        sha = None
        if get.status_code == 404:
            data = {"schema": 1, "runs": {}}
        else:
            get.raise_for_status()
            remote = get.json()
            sha = remote["sha"]
            data = json.loads(base64.b64decode(remote["content"]).decode("utf-8"))
        entry = data.setdefault("runs", {}).setdefault(run_id, {})
        entry[platform] = {
            "status": "published",
            "remote_id": result.get("video_id") or result.get("media_id"),
            "privacy": result.get("privacy"),
        }
        payload = {
            "message": f"Record {platform} publish for run {run_id}",
            "content": base64.b64encode((json.dumps(data, indent=2) + "\n").encode()).decode(),
            "branch": branch,
        }
        if sha:
            payload["sha"] = sha
        put = requests.put(url, headers=headers, json=payload, timeout=30)
        if put.status_code in (409, 422):
            continue
        put.raise_for_status()
        return
    raise RuntimeError("Could not update publish ledger after three attempts")
