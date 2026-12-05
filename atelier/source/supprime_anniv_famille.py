#!/usr/bin/env python3
"""Retire de « Famille — Enfants » les anniversaires désormais tenus par l'agenda « Anniversaire ».

Accord de Nicolas le 03/12/2026 (l'agenda est partagé avec Pauline, d'où l'accord explicite).
Chaque identifiant supprimé est écrit dans le journal AVANT la suppression, pour restauration.

    python3 supprime_anniv_famille.py               # contrôle seul
    python3 supprime_anniv_famille.py --supprimer   # supprime
"""
from __future__ import annotations

import argparse
import json
import pathlib
import unicodedata
from datetime import datetime

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

JETON = pathlib.Path("/opt/data/credentials/gcal-token.json")
JOURNAL = pathlib.Path("/opt/data/famille/agenda/journal-suppressions-anniv.json")
SRC = "[secret-masqué]"

# (mois, jour, fragment de titre normalisé) — un par anniversaire repris dans l'agenda Anniversaire.
CIBLES = [
    (1, 17, "maxime"),
    (4, 2, "gaelle manche"),
    (4, 2, "julie viltou"),
    (6, 3, "lilou"),
    (6, 13, "renaud"),
    (6, 13, "leonard"),
    (6, 26, "nina"),
    (6, 27, "sophie"),
    (9, 26, "mila"),
    (10, 9, "lisa"),
    (10, 19, "layla"),
    (3, 20, "noemie"),
    (8, 21, "margaux"),
    (7, 1, "mathilde"),
]


def normaliser(texte: str) -> str:
    texte = unicodedata.normalize("NFD", texte or "")
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    return " ".join(texte.lower().replace("\xa0", " ").replace("🎂", "").split())


def service():
    infos = json.loads(JETON.read_text(encoding="utf-8"))
    c = Credentials.from_authorized_user_info(infos)
    if c.expired and c.refresh_token:
        c.refresh(Request())
        JETON.write_text(c.to_json(), encoding="utf-8")
        JETON.chmod(0o600)
    return build("calendar", "v3", credentials=c, cache_discovery=False)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--supprimer", action="store_true")
    a = p.parse_args()

    svc = service()
    a_supprimer = []
    jeton = None
    while True:
        r = svc.events().list(calendarId=SRC, singleEvents=False, maxResults=2500,
                              pageToken=jeton).execute()
        for e in r.get("items", []):
            t = normaliser(e.get("summary"))
            st = e.get("start", {})
            d = (st.get("date") or st.get("dateTime") or "")[:10]
            if len(d) != 10:
                continue
            mois, jour = int(d[5:7]), int(d[8:10])
            for cm, cj, frag in CIBLES:
                if (mois, jour) == (cm, cj) and frag in t:
                    a_supprimer.append({"id": e["id"], "titre": e.get("summary"),
                                        "debut": d, "recurrence": bool(e.get("recurrence"))})
                    break
        jeton = r.get("nextPageToken")
        if not jeton:
            break

    print(f"à supprimer de « Famille — Enfants » : {len(a_supprimer)}")
    for e in sorted(a_supprimer, key=lambda x: x["debut"][5:]):
        print(f"  {e['debut']} | {e['titre']!r} | série={e['recurrence']} | {e['id']}")

    if not a.supprimer:
        print("\nContrôle seul. --supprimer pour effacer.")
        return 0

    journal = json.loads(JOURNAL.read_text(encoding="utf-8")) if JOURNAL.exists() else []
    for e in a_supprimer:
        entree = dict(e, calendrier=SRC, supprime_le=datetime.now().isoformat(timespec="seconds"))
        journal.append(entree)
        JOURNAL.parent.mkdir(parents=True, exist_ok=True)
        JOURNAL.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
        try:
            svc.events().delete(calendarId=SRC, eventId=e["id"]).execute()
            print(f"  supprimé : {e['titre']} ({e['debut']})")
        except HttpError as exc:
            # 404/410 : l'occurrence est partie avec sa série — rien à faire, on continue.
            if exc.resp.status in (404, 410):
                print(f"  déjà parti avec sa série : {e['titre']} ({e['debut']})")
            else:
                raise
    print(f"journal : {JOURNAL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
