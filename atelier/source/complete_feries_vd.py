#!/usr/bin/env python3
"""Complète les jours fériés vaudois manquants dans le calendrier Famille — Enfants."""
import datetime as dt

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

FAM = "[secret-masqué]"
MANQUANTS = [("2026-12-25", "Noël"), ("2027-01-01", "Nouvel An"),
             ("2027-01-02", "Saint-Berchtold"), ("2027-05-06", "Ascension")]

svc = build("calendar", "v3", credentials=Credentials.from_authorized_user_file(
    "/opt/data/credentials/gcal-token.json", ["https://www.googleapis.com/auth/calendar"]),
    cache_discovery=False)

existants, token = set(), None
while True:
    r = svc.events().list(calendarId=FAM, timeMin="2026-01-01T00:00:00Z", singleEvents=True,
                          maxResults=2500, pageToken=token).execute()
    for e in r.get("items", []):
        d = e.get("start", {}).get("date")
        if d:
            existants.add((d, e.get("summary")))
    token = r.get("nextPageToken")
    if not token:
        break

for jour, nom in MANQUANTS:
    titre = f"Férié VD — {nom}"
    if (jour, titre) in existants:
        print(f"déjà là : {titre} {jour}")
        continue
    fin = (dt.date.fromisoformat(jour) + dt.timedelta(days=1)).isoformat()
    ev = svc.events().insert(calendarId=FAM, body={
        "summary": titre, "start": {"date": jour}, "end": {"date": fin},
        "transparency": "transparent"}).execute()
    relu = svc.events().get(calendarId=FAM, eventId=ev["id"]).execute()
    print(f"ajouté et relu : {relu['start']['date']} · {relu['summary']}")
