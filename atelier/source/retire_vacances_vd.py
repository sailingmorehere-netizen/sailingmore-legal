#!/usr/bin/env python3
"""Retire du calendrier Famille — Enfants les plages « Vacances VD — … » (Suisse).

Les jours fériés vaudois (« Férié VD — … ») sont conservés : Nicolas les garde.
Journal complet avant suppression ; aperçu par défaut, `--ecrire` pour supprimer.
"""
import datetime as dt
import json
import pathlib
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

FAM = "[secret-masqué]"
JOURNAL = pathlib.Path("/opt/data/famille/agenda/journal-suppressions.json")

svc = build("calendar", "v3", credentials=Credentials.from_authorized_user_file(
    "/opt/data/credentials/gcal-token.json", ["https://www.googleapis.com/auth/calendar"]),
    cache_discovery=False)
ecrire = "--ecrire" in sys.argv

cibles, token = [], None
while True:
    r = svc.events().list(calendarId=FAM, singleEvents=False, maxResults=250, pageToken=token,
                          showDeleted=False).execute()
    for e in r.get("items", []):
        t = (e.get("summary") or "")
        if t.startswith("Vacances VD"):
            cibles.append(e)
    token = r.get("nextPageToken")
    if not token:
        break

print(f"{len(cibles)} plage(s) de vacances suisses trouvée(s)")
hist = json.loads(JOURNAL.read_text(encoding="utf-8")) if JOURNAL.exists() else []
for e in cibles:
    d = e["start"].get("date") or e["start"].get("dateTime")
    f = e["end"].get("date") or e["end"].get("dateTime")
    print(f"  {d} → {f} | {e['summary']}")
    if not ecrire:
        continue
    hist.append({"supprime_le": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "motif": "vacances suisses retirées du calendrier famille (fériés VD conservés)",
                 "agenda": "Famille — Enfants", "evenement": e})
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    JOURNAL.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding="utf-8")
    svc.events().delete(calendarId=FAM, eventId=e["id"], sendUpdates="none").execute()

if not ecrire:
    print("\nAperçu seulement — relancer avec --ecrire.")
else:
    restes, feries, token = [], 0, None
    while True:
        r = svc.events().list(calendarId=FAM, singleEvents=False, maxResults=250,
                              pageToken=token, showDeleted=False).execute()
        for e in r.get("items", []):
            t = (e.get("summary") or "")
            if t.startswith("Vacances VD"):
                restes.append(t)
            if t.startswith("Férié"):
                feries += 1
        token = r.get("nextPageToken")
        if not token:
            break
    print(f"\nCONTRÔLE : {len(restes)} « Vacances VD » restante(s), {feries} jour(s) férié(s) intact(s)")
