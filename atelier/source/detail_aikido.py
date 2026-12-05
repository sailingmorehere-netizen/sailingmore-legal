#!/usr/bin/env python3
"""Détail des séries aïkido : récurrence complète et occurrences à venir."""
import datetime as dt
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

FAM = "[secret-masqué]"
IDS = {
    "_74r38hho6ook2b9j8d0kcb9k8h0jgb9o61236b9n8cqjada66ksk2cpg6o": "Aikido Benj (ancienne, 2025-2026)",
    "sjmb1ceadm0pok3v6s8sjbthbs": "⏳ Aïkido Benjamin",
    "of5iujdoqvn79hctc9u8nr60fs": "⏳ Préparer le sac d'Aïkido de Benjamin",
}
creds = Credentials.from_authorized_user_file("/opt/data/credentials/gcal-token.json",
                                              ["https://www.googleapis.com/auth/calendar"])
svc = build("calendar", "v3", credentials=creds, cache_discovery=False)
now = dt.datetime.now(dt.timezone.utc)
for eid, label in IDS.items():
    e = svc.events().get(calendarId=FAM, eventId=eid).execute()
    print(f"--- {label} | {e['summary']} | {e['status']}")
    print("  récurrence:", e.get("recurrence"))
    try:
        inst = svc.events().instances(calendarId=FAM, eventId=eid, timeMin=now.isoformat(),
                                      singleEvents=True, maxResults=5).execute().get("items", [])
        print(f"  prochaines occurrences : {len(inst)}")
        for i in inst:
            print(f"    {i['start'].get('dateTime')}")
    except Exception as ex:
        print("  instances:", ex)
