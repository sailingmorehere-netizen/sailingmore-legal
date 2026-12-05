#!/usr/bin/env python3
"""Tout ce qui ressemble à des vacances / fériés suisses dans les deux agendas famille."""
import datetime as dt
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

AGENDAS = {
    "Famille": "family02209288651661938880@group.calendar.google.com",
    "Famille — Enfants": "[secret-masqué]",
}
creds = Credentials.from_authorized_user_file("/opt/data/credentials/gcal-token.json",
                                              ["https://www.googleapis.com/auth/calendar"])
svc = build("calendar", "v3", credentials=creds, cache_discovery=False)
now = dt.datetime.now(dt.timezone.utc)
for nom, cid in AGENDAS.items():
    print(f"\n=== {nom} ===")
    token = None
    while True:
        r = svc.events().list(calendarId=cid, singleEvents=False, maxResults=250,
                              pageToken=token, showDeleted=False).execute()
        for e in r.get("items", []):
            t = (e.get("summary") or "")
            tl = t.lower()
            if any(k in tl for k in ("vacance", "férié", "ferie", "vaud", "suisse", "vérité", "jeûne")):
                debut = e["start"].get("dateTime") or e["start"].get("date")
                fin = e["end"].get("dateTime") or e["end"].get("date")
                print(f"{e['status']:9} {debut[:16]} → {fin[:16]} | {t} | id={e['id']}")
        token = r.get("nextPageToken")
        if not token:
            break
