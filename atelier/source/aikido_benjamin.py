#!/usr/bin/env python3
"""Aïkido de Benjamin — OBSOLÈTE depuis le 02/12/2026 : Benjamin a été désinscrit, ses deux séries
(séance du jeudi 17 h 30 et rappel du sac à 07 h 45) ont été supprimées de l'agenda Famille — Enfants.
Ne relancer avec --creer que si l'inscription reprend : le script recréerait les deux séries jusqu'en
juillet 2027.

Historique : série du jeudi soir + rappel du sac, hors vacances scolaires (zone A).

Deux séries, mêmes règles de bornage :
  · « Aïkido Benjamin » — jeudi 17 h 30 → 18 h 30, agenda Famille — Enfants ;
  · « Préparer le sac d'Aïkido de Benjamin » — jeudi 07 h 45 → 08 h 00, mêmes dates.

Chacune est une série bornée : une RRULE semestrielle (septembre → début juillet), plus une EXDATE
par vacance scolaire française. Une EXDATE doit porter **l'heure exacte de l'occurrence**, sinon elle
n'exclut rien et ne signale aucune erreur (skill calendrier-google-partage).

Aperçu par défaut ; `--creer` écrit et relit. Aucune suppression, aucune modification d'un événement
existant : si une série Aïkido est déjà là, le script s'arrête et le dit.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
FAM = "[secret-masqué]"
JETON = "/opt/data/credentials/gcal-token.json"
VACANCES = pathlib.Path("/opt/data/credentials/vacances-france.ics")
JOURNAL = pathlib.Path("/opt/data/famille/agenda/journal-aikido.json")
PREMIERE = dt.date(2026, 11, 12)                       # premier jeudi après aujourd'hui
FIN_ANNEE = dt.date(2027, 7, 3)                        # fin d'année scolaire, série bornée
HORAIRE = {"aikido": (17, 30, 18, 30), "sac": (7, 45, 8, 0)}
TITRES = {"aikido": "Aïkido Benjamin", "sac": "Préparer le sac d'Aïkido de Benjamin"}


def service():
    creds = Credentials.from_authorized_user_file(JETON, ["https://www.googleapis.com/auth/calendar"])
    return build("calendar", "v3", credentials=creds, cache_discovery=False)


def plages_vacances() -> list[tuple[dt.date, dt.date]]:
    """Plages scolaires zone A, lues dans le flux officiel reconstruit (DTEND exclusif)."""
    plages, debut = [], None
    for brute in VACANCES.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
        if brute.startswith("DTSTART;VALUE=DATE:"):
            debut = dt.datetime.strptime(brute.split(":", 1)[1].strip(), "%Y%m%d").date()
        elif brute.startswith("DTEND;VALUE=DATE:") and debut:
            fin = dt.datetime.strptime(brute.split(":", 1)[1].strip(), "%Y%m%d").date()
            plages.append((debut, fin))
            debut = None
    return sorted(plages)


def exdates(cle: str, plages: list[tuple[dt.date, dt.date]]) -> list[str]:
    """Une EXDATE par jeudi tombant dans une plage de vacances, à l'heure exacte de l'occurrence."""
    h, m, _, _ = HORAIRE[cle]
    lignes, jour = [], PREMIERE
    while jour <= FIN_ANNEE:
        if any(d <= jour < f for d, f in plages):
            lignes.append(f"EXDATE;TZID=Europe/Paris:{jour:%Y%m%d}T{h:02d}{m:02d}00")
        jour += dt.timedelta(days=7)
    return lignes


def recurrence(cle: str, plages: list[tuple[dt.date, dt.date]]) -> list[str]:
    return (["RRULE:FREQ=WEEKLY;BYDAY=TH;UNTIL=20270701T215959Z"] + exdates(cle, plages))


def corps(cle: str, plages) -> dict:
    h1, m1, h2, m2 = HORAIRE[cle]
    debut = dt.datetime.combine(PREMIERE, dt.time(h1, m1), PARIS)
    fin = dt.datetime.combine(PREMIERE, dt.time(h2, m2), PARIS)
    c = {"summary": TITRES[cle],
         "start": {"dateTime": debut.isoformat(), "timeZone": "Europe/Paris"},
         "end": {"dateTime": fin.isoformat(), "timeZone": "Europe/Paris"},
         "recurrence": recurrence(cle, plages),
         "reminders": {"useDefault": False, "overrides": [{"method": "popup", "minutes": 0}]}}
    if cle == "aikido":
        c["description"] = "Séance hebdomadaire, 17 h 30 – 18 h 30. Pas de séance pendant les vacances scolaires (zone A)."
    else:
        c["description"] = "Préparer le sac d'Aïkido pour la séance du soir. Pas de rappel pendant les vacances scolaires."
    return c


def aikido_existant(svc) -> list[dict]:
    """Contrôle d'anti-doublon : toute série ou occurrence Aïkido à venir dans les huit agendas."""
    trouve = []
    for c in svc.calendarList().list(maxResults=50).execute().get("items", []):
        if c.get("accessRole") not in ("owner", "writer"):
            continue
        try:
            r = svc.events().list(calendarId=c["id"], timeMin=dt.datetime.now(dt.timezone.utc).isoformat(),
                                  singleEvents=True, maxResults=250).execute()
        except Exception:
            continue
        for e in r.get("items", []):
            if "aïkido" in (e.get("summary") or "").lower() or "aikido" in (e.get("summary") or "").lower():
                trouve.append({"agenda": c.get("summary"), "titre": e.get("summary"),
                               "debut": e["start"].get("dateTime") or e["start"].get("date")})
    return trouve


def main() -> int:
    creer = "--creer" in sys.argv
    plages = plages_vacances()
    svc = service()

    deja = aikido_existant(svc)
    if deja:
        print("Une entrée Aïkido existe déjà — rien n'est écrit :")
        for d in deja[:10]:
            print(f"  {d['debut']} · {d['titre']} · {d['agenda']}")
        return 1

    for cle in ("aikido", "sac"):
        c = corps(cle, plages)
        ex = [l for l in c["recurrence"] if l.startswith("EXDATE")]
        print(f"=== {c['summary']} ===")
        print(f"  {c['start']['dateTime'][:16]} → {c['end']['dateTime'][11:16]}, du {PREMIERE} au {FIN_ANNEE}")
        print(f"  {len(ex)} jeudis exclus (vacances) : " + ", ".join(l.split(":")[1][:8] for l in ex))
        if not creer:
            continue
        ev = svc.events().insert(calendarId=FAM, body=c).execute()
        relu = svc.events().get(calendarId=FAM, eventId=ev["id"]).execute()
        print(f"  écrit et relu : {relu['id']} · {relu['summary']} · {relu['start']['dateTime'][:16]}")
        JOURNAL.parent.mkdir(parents=True, exist_ok=True)
        hist = json.loads(JOURNAL.read_text(encoding="utf-8")) if JOURNAL.exists() else []
        hist.append({"date": dt.datetime.now(PARIS).isoformat(timespec="minutes"), "id": relu["id"],
                     "titre": relu["summary"], "debut": relu["start"]["dateTime"],
                     "recurrence": relu.get("recurrence", [])})
        JOURNAL.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding="utf-8")
    if not creer:
        print("\nAperçu seulement — rien n'a été écrit. Relancer avec --creer après accord.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
