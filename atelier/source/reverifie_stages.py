#!/usr/bin/env python3
"""Relit la page `lien` des offres de stages affichées et ne renouvelle `verifie` que sur preuve.

Une offre disparaît de stages.html `PEREMPTION_JOURS` après sa date `verifie` (scripts/stages_page.py).
`verifie` n'est avancée que si la page répond 200 ET porte, dans son texte visible : le titre de l'offre,
le prix (collé à sa devise) quand l'offre en a un, la date de début quand elle en a une.
Aucun autre champ n'est écrit. Un refus du site (403, etc.) n'est pas contourné. Lecture seule (GET).

Usage : python3 scripts/reverifie_stages.py [--ecrire] [--avant AAAA-MM-JJ]
Résultat détaillé : cache/reverif/resultat.json (pages gardées 24 h dans cache/reverif/).
"""
import concurrent.futures as cf
import hashlib
import html
import json
import re
import shutil
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "projets/sailingmore"
FICHIERS = ["stages.json", "stages-ajout-2026-11-25.json", "stages-ajout-disciplines-2026-11-29.json"]
CACHE = RACINE / "cache/reverif"
AUJ = date.today().isoformat()

MOIS = [
    "janvier january januar jan januari gennaio enero janeiro stycznia", "fevrier february februar feb februari febbraio febrero fevereiro lutego",
    "mars march marz maart mar marzo marco marca", "avril april apr aprile abril kwietnia",
    "mai may mei maggio mayo maio maja", "juin june juni jun giugno junio junho czerwca",
    "juillet july juli jul luglio julio julho lipca", "aout august aug augustus agosto sierpnia",
    "septembre september sep sept settembre septiembre setembro wrzesnia", "octobre october oktober oct okt ottobre octubre outubro pazdziernika",
    "novembre november nov noviembre novembro listopada", "decembre december dezember dec dez dicembre diciembre dezembro grudnia",
]
DEVISES = {"EUR": r"€|eur|euro|euros", "GBP": r"£|gbp", "CHF": r"chf|fr\.|sfr", "USD": r"\$|usd",
           "HUF": r"ft|huf|forint", "RON": r"lei|ron", "PLN": r"zl|zł|pln", "SEK": r"kr|sek",
           "DKK": r"kr|dkk", "NOK": r"kr|nok", "BGN": r"лв|bgn|lv"}


def sans_accents(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))


def texte_visible(page):
    page = re.sub(r"(?is)<(script|style|noscript|template)\b.*?</\1>|<!--.*?-->", " ", page)
    page = html.unescape(re.sub(r"<[^>]+>", " ", page))
    return re.sub(r"\s+", " ", sans_accents(page)).casefold()


def mots(t):
    return " " + " ".join(re.findall(r"\w+", sans_accents(html.unescape(t)).casefold())) + " "


def titre_present(titre, txt_mots):
    return len(mots(titre).strip()) >= 4 and mots(titre) in txt_mots


def prix_present(prix, devise, txt):
    entier, cents = int(prix), round((prix - int(prix)) * 100)
    s = str(entier)
    groupes = []
    while s:
        groupes.insert(0, s[-3:])
        s = s[:-3]
    nombre = r"[ .,'’]?".join(groupes)
    queue = rf"[.,]{cents:02d}" if cents else r"(?:[.,](?:00|-|–))?"
    n = rf"(?<![\d.,]){nombre}{queue}(?![.,]?\d)"
    d = DEVISES.get(devise or "EUR")
    if not d:
        return False
    d = sans_accents(d)
    return bool(re.search(rf"(?:{d})\s?{n}|{n}\s?(?:,-\s?)?(?:{d})(?![a-z])", txt))


def date_presente(iso, txt):
    a, m, j = (int(x) for x in iso.split("-"))
    if re.search(rf"(?<!\d)(?:0?{j}[./-]0?{m}[./-](?:{a}|{a % 100})|{a}-{m:02d}-{j:02d})(?!\d)", txt):
        return True
    noms = "|".join(MOIS[m - 1].split())
    # jour + mois en lettres, et l'année écrite dans les 25 caractères qui suivent
    return bool(re.search(rf"(?<!\d)0?{j}(?:st|nd|rd|th|er|\.|º)?\s(?:de\s)?(?:{noms})\b.{{0,25}}?{a}"
                          rf"|\b(?:{noms})\s0?{j}(?:st|nd|rd|th)?,?\s{a}", txt))


def lire(lien):
    f = CACHE / (hashlib.md5(lien.encode()).hexdigest() + ".html")
    if f.exists() and time.time() - f.stat().st_mtime < 86400:
        return 200, f.read_text(encoding="utf-8"), date.fromtimestamp(f.stat().st_mtime).isoformat()
    url = urllib.parse.quote(lien, safe=":/?&=#%+,;@!$'()*-._~")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; relecture-liens)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            brut = r.read(4_000_000)
            page = brut.decode(r.headers.get_content_charset() or "utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return getattr(e, "code", type(e).__name__), "", None
    f.write_text(page, encoding="utf-8")
    return 200, page, AUJ


def main():
    avant = sys.argv[sys.argv.index("--avant") + 1] if "--avant" in sys.argv else AUJ
    bases = {n: json.loads((BASE / n).read_text(encoding="utf-8")) for n in FICHIERS if (BASE / n).exists()}
    cibles = [(n, o) for n, d in bases.items() for o in d["offres"]
              if not o.get("hors_offre") and not o.get("info") and o.get("lien", "").startswith("http")
              and (o.get("verifie") or "") < avant and not (o.get("fin") and o["fin"] < AUJ)]
    CACHE.mkdir(parents=True, exist_ok=True)
    hotes = defaultdict(set)
    for _, o in cibles:
        hotes[urllib.parse.urlsplit(o["lien"]).netloc].add(o["lien"])
    pages, debut = {}, time.time()

    def hote(liens):
        for l in sorted(liens):
            if time.time() - debut > 480:
                return
            pages[l] = lire(l)
            time.sleep(0.5)

    with cf.ThreadPoolExecutor(12) as ex:
        list(ex.map(hote, hotes.values()))

    resultat, bilan = [], Counter()
    for n, o in cibles:
        statut, page, lue_le = pages.get(o["lien"], ("non lu", "", None))
        manque = []
        if statut != 200:
            manque.append(f"page {statut}")
        else:
            txt = texte_visible(page)
            if not titre_present(o["titre"], mots(txt)):
                manque.append("titre")
            if o.get("prix") is not None and not prix_present(float(o["prix"]), o.get("devise"), txt):
                manque.append("prix")
            if o.get("debut") and (o["debut"] < AUJ or not date_presente(o["debut"], txt)):
                manque.append("date")
        bilan["confirmée" if not manque else "+".join(manque)] += 1
        resultat.append({"fichier": n, "ecole": o.get("ecole_slug"), "titre": o["titre"], "lien": o["lien"],
                         "prix": o.get("prix"), "debut": o.get("debut"), "verifie": o.get("verifie"), "manque": manque})
        if not manque:
            o["verifie"] = lue_le  # date de la lecture réelle, pas celle d'une relance sur cache
    (CACHE / "resultat.json").write_text(json.dumps(resultat, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(cibles)} offres visées, {len(pages)} pages lues")
    for k, v in bilan.most_common():
        print(f"  {v:4} {k}")
    if "--ecrire" in sys.argv:
        for n, d in bases.items():
            f = BASE / n
            brut = f.read_text(encoding="utf-8")
            m = re.match(r"\{\n( +)", brut)
            sauvegarde = CACHE / f"{n}.avant-{AUJ}"
            if not sauvegarde.exists():
                shutil.copyfile(f, sauvegarde)
            f.write_text(json.dumps(d, ensure_ascii=False, indent=len(m.group(1)) if m else None,
                                    separators=None if m else (",", ":")) + ("\n" if brut.endswith("\n") else ""),
                         encoding="utf-8")
        print("écrit")


if __name__ == "__main__":
    main()
