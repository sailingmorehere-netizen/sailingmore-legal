#!/usr/bin/env python3
"""Supprime les deux séries aïkido à venir (séance + rappel du matin), journal complet avant.

Benjamin a été désinscrit de l'aïkido (02/12/2026). Aperçu par défaut, --ecrire pour supprimer.
"""
import datetime as dt
import json
import pathlib
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

FAM = "[secret-masqué]"
CIBLES = {
    "sjmb1ceadm0pok3v6s8sjbthbs": "⏳ Aïkido Benjamin (jeudi 17 h 30)",
    "of5iujdoqvn79hctc9u8nr60fs": "⏳ Préparer le sac d'Aïkido de Benjamin (jeudi 07 h 45)",
}
JOURNAL = pathlib.Path("/opt/data/famille/agenda/journal-suppressions.json")

creds = Credentials.from_authorized_user_file("/opt/data/credentials/gcal-token.json",
                                              ["https://www.googleapis.com/auth/calendar"])
svc = build("calendar", "v3", credentials=creds, cache_discovery=False)
ecrire = "--ecrire" in sys.argv
hist = json.loads(JOURNAL.read_text(encoding="utf-8")) if JOURNAL.exists() else []

for eid, label in CIBLES.items():
    try:
        ev = svc.events().get(calendarId=FAM, eventId=eid).execute()
    except Exception as ex:
        print(f"{label} : déjà absente ({ex}) — rien à faire")
        continue
    print(f"{label}\n  {ev['start'].get('dateTime')} · {ev.get('recurrence', [''])[-1]}")
    if not ecrire:
        continue
    hist.append({"supprime_le": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "motif": "Benjamin désinscrit de l'aïkido", "agenda": "Famille — Enfants",
                 "evenement": ev})
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    JOURNAL.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding="utf-8")
    svc.events().delete(calendarId=FAM, eventId=eid, sendUpdates="none").execute()
    print("  supprimée.")

if not ecrire:
    print("\nAperçu seulement — relancer avec --ecrire.")

# Contrôle : plus rien d'aïkido ni de « sac » à venir dans l'agenda
if ecrire:
    restes, token = [], None
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    while True:
        r = svc.events().list(calendarId=FAM, timeMin=now, singleEvents=True,
                              maxResults=250, pageToken=token).execute()
        for e in r.get("items", []):
            t = (e.get("summary") or "").lower()
            if "kido" in t or ("sac" in t and "benjamin" in t):
                restes.append((e["start"].get("dateTime"), e["summary"]))
        token = r.get("nextPageToken")
        if not token:
            break
    print(f"\nCONTRÔLE : {len(restes)} occurrence(s) aïkido/sac encore à venir")
    for x in restes:
        print("  ", x)
