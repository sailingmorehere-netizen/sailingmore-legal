#!/usr/bin/env python3
"""Tient à jour le calendrier de rugby de Benjamin dans l'agenda « Famille — Enfants ».

Google refuse l'abonnement direct à cette adresse (`calendarList.insert` → 404), donc on recopie
les événements et on les resynchronise : chaque événement porte l'UID SportEasy dans ses propriétés
privées, ce qui permet de le mettre à jour ou de le supprimer sans jamais toucher au reste.

 Le jeton OAuth `gcal-token.json` est mort depuis le 07/11 (refresh token d'application en mode test,
périmé au bout de sept jours) : l'écriture passe donc par le compte de service, comme gcal.py.

    python3 scripts/sync_rugby.py            # synchronise
    python3 scripts/sync_rugby.py --simule   # montre ce qui changerait

L'état des correspondances UID → identifiant Google vit dans `cache/etat/rugby.json`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CLE_SA = "/opt/data/credentials/gcal-service-account.json"
JETON = "/opt/data/credentials/gcal-token.json"   # repli seulement, à ne plus utiliser
PORTEES = ["https://www.googleapis.com/auth/calendar"]
AGENDA = "[secret-masqué]"
SOURCE = ("https://calendar.sporteasy.net/icalendars/team/3981646/"
          "d054a10f62264167b4ec3969245dcf48.ics")
ETAT = Path("/opt/data/cache/etat/rugby.json")
BASE = "https://www.googleapis.com/calendar/v3"
PREFIXE = "[Rugby] "


def jeton() -> str:
    """Accès par le compte de service. Sans lui, l'ancien jeton OAuth, qui ne répond plus."""
    try:
        from google.oauth2 import service_account
        import google.auth.transport.requests as gtr
        c = service_account.Credentials.from_service_account_file(CLE_SA, scopes=PORTEES)
        c.refresh(gtr.Request())
        return c.token
    except Exception:                            # noqa: BLE001
        pass
    t = json.load(open(JETON))
    d = urllib.parse.urlencode({
        "client_id": t["client_id"], "client_secret": t["client_secret"],
        "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(t["token_uri"], data=d), timeout=30))["access_token"]


def appel(at: str, chemin: str, corps: dict | None = None, methode: str = "GET") -> dict:
    # Le compte de service n'a pas cet agenda dans sa `calendarList` (404 sur calendarList.get) ;
    # la lecture et l'écriture directe par identifiant marchent, c'est ce qu'on utilise.
    # Un corps vide est refusé (400) : on n'envoie `data` que s'il y a vraiment quelque chose.
    donnees = json.dumps(corps).encode() if corps is not None else None
    entetes = {"Authorization": f"Bearer {at}"}
    if donnees:
        entetes["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{BASE}/{chemin}", data=donnees, headers=entetes, method=methode)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r) if r.length != 0 else {}


PROPRES: set[str] = set()   # identifiants créés par le compte de service, seuls modifiables


def evenements() -> list[dict]:
    brut = urllib.request.urlopen(SOURCE, timeout=60).read().decode("utf-8", "replace").replace("\r\n", "\n")
    brut = re.sub(r"\n[ \t]", "", brut)  # lignes pliées
    out = []
    for bloc in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", brut, re.S):
        def champ(nom: str) -> str:
            m = re.search(rf"^{nom}[^:]*:(.*)$", bloc, re.M)
            return m.group(1).strip() if m else ""
        debut, fin = champ("DTSTART"), champ("DTEND")
        if not debut:
            continue
        out.append({"uid": champ("UID"), "titre": champ("SUMMARY"), "debut": debut, "fin": fin})
    return out


def normalise(horodatage: str) -> str:
    """20260923T153000Z → 2026-09-23T15:30:00Z (les heures flottantes restent locales)."""
    m = re.match(r"(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})(Z?)$", horodatage)
    if not m:
        return horodatage
    a, mo, j, h, mi, s, z = m.groups()
    return f"{a}-{mo}-{j}T{h}:{mi}:{s}{z or ''}"


def _utc(valeur: str) -> str:
    """« 2026-09-23T17:30:00+02:00 » → « 2026-09-23T15:30 » (comparaison avec la source)."""
    from datetime import datetime, timezone
    try:
        return (datetime.fromisoformat(valeur.replace("Z", "+00:00"))
                .astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M"))
    except ValueError:
        return valeur[:16]


def main() -> int:
    ap = argparse.ArgumentParser(description="Resynchronise le calendrier de rugby dans l'agenda famille.")
    ap.add_argument("--simule", action="store_true")
    a = ap.parse_args()

    at = jeton()
    items = evenements()
    if not items:
        print("aucun événement lu dans le calendrier du club : rien fait")
        return 1
    try:
        etat = json.loads(ETAT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        etat = {}

    base = f"calendars/{urllib.parse.quote(AGENDA)}/events"

    def existants_par_uid() -> dict[str, list[dict]]:
        """Table uid SportEasy → copies présentes, **paginée et sans `singleEvents`**.

        Ne jamais la reconstruire avec `singleEvents=true` sur une seule page : les séries
        quotidiennes (dentiste, garderie) saturent les 250 premiers résultats avant d'atteindre
        le rugby, la table revient vide et chaque passage réinsère les 9 événements — c'est ce
        qui a produit jusqu'à 4 copies de chaque entraînement (constaté et nettoyé le
        07/11/2026, voir `scripts/dedup_rugby.py`). Une série compte pour un seul élément ici.
        """
        table: dict[str, list[dict]] = {}
        tok = None
        while True:
            q = f"{base}?maxResults=2500&showDeleted=false"
            if tok:
                q += "&pageToken=" + tok
            r = appel(at, q)
            for e in r.get("items", []):
                u = (e.get("extendedProperties", {}).get("private", {}) or {}).get("sporteasy_uid")
                if u:
                    table.setdefault(u, []).append(e)
            tok = r.get("nextPageToken")
            if not tok:
                return table

    vus, faits = set(), []
    par_uid = existants_par_uid()
    # Seuls les événements que le compte de service a créés lui-même sont modifiables :
    # les autres appartiennent à un compte humain et Google refuse tout patch
    # (`forbiddenForNonCreator`). On remplit donc la liste au lieu de la laisser vide.
    PROPRES.clear()
    PROPRES.update(e["id"] for e in sum(par_uid.values(), [])
                   if (e.get("creator") or {}).get("email", "").endswith(".gserviceaccount.com"))
    for it in items:
        uid = it["uid"] or it["titre"] + it["debut"]
        vus.add(uid)
        corps = {
            "summary": PREFIXE + it["titre"],
            "start": {"dateTime": normalise(it["debut"]), "timeZone": "Europe/Paris"},
            "end": {"dateTime": normalise(it["fin"] or it["debut"]), "timeZone": "Europe/Paris"},
            "extendedProperties": {"private": {"sporteasy_uid": uid}},
            "source": {"title": "SportEasy", "url": SOURCE},
            # un seul rappel, deux heures avant (Nicolas ne veut pas celui de la veille)
            "reminders": {"useDefault": False, "overrides": [
                {"method": "popup", "minutes": 120},
            ]},
        }
        copies = par_uid.get(uid, [])
        if len(copies) > 1:
            faits.append(f"{len(copies)} copies · {it['titre']} — lancer scripts/dedup_rugby.py")
        if copies:
            # la copie propre d'abord (sans ⏳), sinon la plus ancienne
            e = sorted(copies, key=lambda x: ("⏳" in x.get("summary", ""),
                                              x.get("created") or ""))[0]
            # comparaison en UTC : l'API renvoie « 2026-09-23T17:30:00+02:00 » là où la source
            # donne « 20260923T153000Z » — comparer les chaînes brutes déclarait un écart
            # permanent et chaque passage réécrivait l'événement.
            if e.get("summary") == corps["summary"] and _utc(e["start"].get("dateTime", "")) == \
                    normalise(it["debut"])[:16]:
                continue
            if a.simule:
                faits.append(f"modifierait · {it['debut']} · {it['titre']}")
                continue
            if e["id"] not in PROPRES:
                # Google refuse de modifier l'événement d'un autre : forbiddenForNonCreator.
                # Un ancien passage l'a créé avec un autre compte, on le laisse et on le dit.
                print(f"  laissé · « {(e.get('summary') or '')[:40]} » appartient à "
                      f"{(e.get('creator') or {}).get('email', 'un autre compte')}")
                continue
            appel(at, f"{base}/{e['id']}", corps, "PATCH")
            faits.append(f"mis à jour · {it['debut']} · {it['titre']}")
        else:
            if a.simule:
                faits.append(f"ajouterait · {it['debut']} · {it['titre']}")
                continue
            e = appel(at, base, corps, "POST")
            faits.append(f"ajouté · {it['debut']} · {it['titre']} · {e['id']}")
            par_uid[uid] = [e]
    # événements retirés du calendrier du club
    for uid, copies in par_uid.items():
        if uid in vus:
            continue
        for e in copies:
            if a.simule:
                faits.append(f"supprimerait · {e.get('summary')}")
                continue
            try:
                if e["id"] in PROPRES:
                    appel(at, f"{base}/{e['id']}", methode="DELETE")
                else:
                    print(f"  laissé · « {(e.get('summary') or '')[:40]} » n'est pas de moi, "
                          "je ne le supprime pas")
                faits.append(f"supprimé · {e.get('summary')}")
            except urllib.error.HTTPError as err:
                faits.append(f"suppression impossible ({err.code}) · {e.get('summary')}")
    if not a.simule:
        ETAT.parent.mkdir(parents=True, exist_ok=True)
        ETAT.write_text(json.dumps({u: c[0]["id"] for u, c in par_uid.items() if c},
                                   indent=1), encoding="utf-8")
    if not faits:
        return 0
    print(f"Rugby Benjamin — {len(items)} événements dans la source, {len(faits)} changement(s) :")
    for l in faits:
        print("  " + l)
    return 0


from cron_dit import habille


if __name__ == "__main__":
    sys.exit(habille(main))
