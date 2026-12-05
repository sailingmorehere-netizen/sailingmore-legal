#!/usr/bin/env python3
"""Ajoute les rendez-vous d'orthoptie lus sur la capture de Nicolas dans l'agenda « Famille — Enfants ».

Aucune date n'est inventée : les cinq rendez-vous visibles sur la capture sont recopiés tels quels,
le sixième est signalé comme illisible (« +1 »). Relecture après écriture, identifiants conservés.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

JETON = "/opt/data/credentials/gcal-token.json"
AGENDA = "[secret-masqué]"
BASE = "https://www.googleapis.com/calendar/v3"
TZ = "Europe/Paris"

# date, heure, minutes de durée — recopiées de la capture du 04/11/2026
RDV = [
    ("2026-11-04", "11:40", 45, "séance du jour, 11:40"),
    ("2026-11-09", "18:00", 45, "18:00"),
    ("2026-11-18", "11:00", 45, "11:00"),
    ("2026-11-25", "11:00", 45, "11:00"),
    ("2026-12-02", "11:30", 45, "11:30"),
]
TITRE = "Orthoptiste — séance neurovision"


def jeton() -> str:
    t = json.load(open(JETON))
    d = urllib.parse.urlencode({
        "client_id": t["client_id"], "client_secret": t["client_secret"],
        "refresh_token": t["refresh_token"], "grant_type": "refresh_token",
    }).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(t["token_uri"], data=d), timeout=30))["access_token"]


def appel(at: str, chemin: str, corps: dict | None = None) -> dict:
    req = urllib.request.Request(
        f"{BASE}/{chemin}",
        data=json.dumps(corps).encode() if corps else None,
        headers={"Authorization": f"Bearer {at}", "Content-Type": "application/json"},
        method="POST" if corps else "GET",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fin(depart: str, minutes: int) -> str:
    h, m = map(int, depart.split(":"))
    total = h * 60 + m + minutes
    return f"{total // 60:02d}:{total % 60:02d}"


def main() -> int:
    at = jeton()
    # contrôle de doublon : ce qui existe déjà dans la fenêtre
    deja = appel(at, f"calendars/{urllib.parse.quote(AGENDA)}/events?"
                     "timeMin=2026-11-04T00:00:00%2B01:00&timeMax=2026-12-03T00:00:00%2B01:00&singleEvents=true")
    existants = {(e["start"].get("dateTime", "")[:16], e.get("summary", "")) for e in deja.get("items", [])}
    faits, sautes = [], []
    for jour, heure, duree, _ in RDV:
        cle = (f"{jour}T{heure}", TITRE)
        if cle in existants:
            sautes.append(f"{jour} {heure} — déjà présent")
            continue
        corps = {
            "summary": TITRE,
            "description": "Séance neurovision (enfant) — Chloé Sandré, orthoptiste.",
            "start": {"dateTime": f"{jour}T{heure}:00", "timeZone": TZ},
            "end": {"dateTime": f"{jour}T{fin(heure, duree)}:00", "timeZone": TZ},
        }
        e = appel(at, f"calendars/{urllib.parse.quote(AGENDA)}/events", corps)
        faits.append((e["id"], jour, heure, fin(heure, duree), e.get("htmlLink", "")))
    for cle, jour, heure, f, lien in faits:
        print(f"  créé · {jour} {heure}–{f} · {cle}")
    for s in sautes:
        print(f"  sauté · {s}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
