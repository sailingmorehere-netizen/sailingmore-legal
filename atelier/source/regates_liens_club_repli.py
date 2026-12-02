# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Lien de repli des régates manage2sail sans lien : la page du CLUB sur manage2sail (vraie URL, lue dans
la colonne « club » de la recherche manage2sail, jamais fabriquée).

La table club -> identifiant vit dans projets/sailingmore/regates-clubs-m2s.json. `regates_collecte.py`
la complète à chaque relevé et appelle `appliquer` avant d'écrire : les liens survivent aux collectes.

À la main (lecture seule sur le réseau), depuis la racine :  python3 scripts/regates_liens_club_repli.py
"""
import html as H
import json
import re
import shutil
import time
import urllib.request
from pathlib import Path

B = Path(__file__).resolve().parent.parent / "projets/sailingmore"
TABLE = B / "regates-clubs-m2s.json"
PAGE_CLUB = "https://www.manage2sail.com/en-US/Club/Detail/"
RECHERCHE = "https://www.manage2sail.com/en-US/search?filterYear={}&page={}"
LIEN_CLUB = re.compile(r'(?s)<td class="clubcolumn">\s*<a href="/[A-Za-z-]+/Club/Detail/([0-9a-f-]{36})">(.*?)</a>')


def nom_club(s: str) -> str:
    return " ".join(H.unescape(s).split())


def clubs_de_page(h: str) -> dict:
    """{nom du club: {identifiants}} lus sur une page de la recherche."""
    t: dict = {}
    for i, nom in LIEN_CLUB.findall(h):
        t.setdefault(nom_club(re.sub(r"<[^>]+>", " ", nom)), set()).add(i)
    return t


def lire_table() -> dict:
    try:
        return json.loads(TABLE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def noter(releve: dict) -> None:
    """Ajoute un relevé à la table. Un nom porté par plusieurs identifiants reste ambigu : liste gardée."""
    t = lire_table()
    for nom, ids in releve.items():
        if nom:
            t[nom] = sorted(set(t.get(nom, [])) | ids)
    TABLE.write_text(json.dumps(t, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def appliquer(regates: list) -> int:
    """Remplit les seuls liens vides, pour les épreuves venues de manage2sail dont le nom de club
    désigne un identifiant et un seul."""
    t = lire_table()
    n = 0
    for e in regates:
        if e.get("lien") or "manage2sail" not in (e.get("sources") or []):
            continue
        ids = t.get(nom_club(e.get("club") or ""), [])
        if len(ids) == 1:
            e["lien"] = PAGE_CLUB + ids[0]
            e["lien_repli"] = "club"
            n += 1
    return n


def lit(u: str) -> str:
    for n in range(3):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        except Exception:  # noqa: BLE001
            time.sleep(2 * (n + 1))
    return ""


def main() -> None:
    cible = B / "regates.json"
    d = json.loads(cible.read_text(encoding="utf-8"))
    annees = sorted({e["debut"][:4] for e in d["regates"]
                     if not e.get("lien") and "manage2sail" in (e.get("sources") or [])})
    releve: dict = {}
    echecs = 0
    for a in annees:
        h = lit(RECHERCHE.format(a, 1))
        m = re.search(r'filterYear=\d+&amp;page=(\d+)">Last', h)
        dernieres = int(m.group(1)) if m else 1
        for pg in range(1, dernieres + 1):
            if pg > 1:
                h = lit(RECHERCHE.format(a, pg))
            echecs += not h
            for nom, ids in clubs_de_page(h).items():
                releve.setdefault(nom, set()).update(ids)
            if pg % 50 == 0:
                print(a, pg, "/", dernieres, flush=True)
    noter(releve)
    sauvegarde = B / "regates.json.bak-avant-lien-42"
    if not sauvegarde.exists():
        shutil.copyfile(cible, sauvegarde)
    n = appliquer(d["regates"])
    cible.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("années", annees, "· clubs relevés", len(releve), "· pages en échec", echecs, "· remplis", n)


if __name__ == "__main__":
    main()
