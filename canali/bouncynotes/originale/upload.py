"""Caricamento su YouTube con la Data API v3 (gratis).
Credenziali da variabili d'ambiente (GitHub Secrets):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
Opzionali: YT_PRIVACY (public|unlisted|private, default public)
           YT_MADE_FOR_KIDS (true|false, default false) -> dichiaralo in modo onesto
"""
import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def upload(path, meta):
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                        token_uri="https://oauth2.googleapis.com/token",
                        scopes=["https://www.googleapis.com/auth/youtube.upload"])
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    body = {
        "snippet": {"title": meta["title"][:100], "description": meta["description"],
                    "tags": meta["tags"], "categoryId": "10", "defaultLanguage": "en"},
        "status": {"privacyStatus": os.environ.get("YT_PRIVACY", "public"),
                   "selfDeclaredMadeForKids": os.environ.get("YT_MADE_FOR_KIDS", "false") == "true"},
    }
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(path, mimetype="video/mp4", chunksize=-1, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    print(f"Caricato: https://youtube.com/shorts/{vid}  (stato: {resp['status']['privacyStatus']})")
    return vid
