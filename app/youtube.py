import json
import os
from pathlib import Path
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from .config import ROOT

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def upload(path, data):
    token = Path(os.getenv("YOUTUBE_TOKEN_FILE", ROOT / "token.json"))
    client = Path(os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", ROOT / "client_secrets.json"))
    if not token.exists() or not client.exists():
        raise RuntimeError("YouTube OAuth JSON missing.")
    credentials = Credentials.from_authorized_user_info(json.loads(token.read_text()), SCOPES)
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        token.write_text(credentials.to_json())
    youtube = build("youtube", "v3", credentials=credentials)
    body = {
        "snippet": {
            "title": data["title"][:100],
            "description": data["description"] + "\n" + " ".join(data["hashtags"]),
            "categoryId": "28",
            "defaultLanguage": "hi"
        },
        "status": {
            "privacyStatus": os.getenv("YOUTUBE_PRIVACY_STATUS", "private"),
            "selfDeclaredMadeForKids": False
        }
    }
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(path), resumable=True)
    )
    return request.execute().get("id")
