#!/usr/bin/env python3
"""Convertit les anniversaires saisis à la main dans « Famille — Enfants » en entrées de
l'agenda « Anniversaire » (journée entière, répétition annuelle).

Ne supprime rien dans « Famille — Enfants » : la suppression attend l'accord de Nicolas
(cet agenda est partagé avec Pauline).

    python3 conversion_anniversaires.py            # contrôle seul
    python3 conversion_anniversaires.py --creer    # écrit dans l'agenda Anniversaire
"""
from __future__ import annotations

import argparse
import json
import pathlib
import unicodedata
from datetime import date, datetime

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

JETON = pathlib.Path("/opt/data/credentials/gcal-token.json")
JOURNAL = pathlib.Path("/opt/data/famille/agenda/journal-conversion-anniversaires.json")
SRC = "[secret-masqué]"
DST = "tu04fdpecjul7m7v4shluc38qg@group.calendar.google.com"

# Anniversaires retenus, à la main, depuis la lecture du 03/12/2026 : (jour, mois, prénom).
# Écartés volontairement car ce ne sont pas des anniversaires de personne :
#   « Apéro pour anniversaire Benjamin », « Prépare carte d'invitation… »,
#   « Demain anniversaire Lilou », « Joyeux anniversaire ! », « Weekend ski … Isidora »,
#   « Anniversaire 7 ans Benjamin », « Anniv Louisa Charlotte et Pauline chez Charlotte ».
A_CONVERTIR = [
    (17, 1, "Maxime"),
    (20, 3, "Noémie"),
    (2, 4, "Gaëlle Manche"),
    (2, 4, "Julie Viltou"),
    (3, 6, "Lilou"),
    (13, 6, "Renaud"),
    (13, 6, "Leonard"),
    (26, 6, "Nina"),
    (27, 6, "Sophie"),
    (26, 9, "Mila"),
    (19, 10, "Layla"),
    (9, 10, "Lisa"),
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


def existants(svc) -> dict[tuple[int, int], list[str]]:
    trouve: dict[tuple[int, int], list[str]] = {}
    jeton = None
    while True:
        r = svc.events().list(calendarId=DST, singleEvents=False, maxResults=2500,
                              pageToken=jeton).execute()
        for e in r.get("items", []):
            d = (e.get("start", {}).get("date") or e.get("start", {}).get("dateTime") or "")[:10]
            if len(d) == 10:
                trouve.setdefault((int(d[5:7]), int(d[8:10])), []).append(e.get("summary") or "")
        jeton = r.get("nextPageToken")
        if not jeton:
            return trouve


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--creer", action="store_true")
    a = p.parse_args()

    svc = service()
    deja = existants(svc)
    aujourdhui = date.today()
    a_faire, sautes = [], []
    for jour, mois, prenom in A_CONVERTIR:
        if (mois, jour) in deja:
            sautes.append((prenom, deja[(mois, jour)][0]))
        else:
            annee = aujourdhui.year if (mois, jour) >= (aujourdhui.month, aujourdhui.day) \
                else aujourdhui.year + 1
            a_faire.append((date(annee, mois, jour), prenom))

    print(f"à créer : {len(a_faire)} · déjà présents : {len(sautes)}")
    for prenom, titre in sautes:
        print(f"  déjà là : {titre} → {prenom} sauté")
    for d, prenom in a_faire:
        print(f"  {d.isoformat()} → Anniversaire {prenom}")

    if not a.creer:
        print("\nContrôle seul. --creer pour écrire.")
        return 0

    journal = json.loads(JOURNAL.read_text(encoding="utf-8")) if JOURNAL.exists() else []
    for d, prenom in a_faire:
        corps = {"summary": f"Anniversaire {prenom}",
                 "start": {"date": d.isoformat()},
                 "end": {"date": d.isoformat()},
                 "recurrence": ["RRULE:FREQ=YEARLY"],
                 "transparency": "transparent"}
        cree = svc.events().insert(calendarId=DST, body=corps).execute()
        journal.append({"id": cree["id"], "titre": corps["summary"],
                        "cree_le": datetime.now().isoformat(timespec="seconds"),
                        "source_calendrier": SRC})
        print(f"  créé : {corps['summary']} ({cree['id']})")
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    JOURNAL.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"journal : {JOURNAL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
