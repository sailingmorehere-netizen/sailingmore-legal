#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Importeur : Elan, Alubat et Wauquiez, d'après la fiche technique publiée par le chantier.

N'écrit aucun HTML (seul fiches_bateaux.py le fait). Chaque cote est recopiée ci-dessous avec son libellé et sa
valeur tels que la page les écrit ; le script refuse toute citation introuvable dans la page relevée.
Rejouable : seules les fiches `releve_par = chantiers-t11` sont reconstruites (images conservées).
    python3 scripts/fiches_bateaux_chantiers2.py --relever   # GET seuls -> cache/chantiers-t11/pages.json
    python3 scripts/fiches_bateaux_chantiers2.py [--ecrire]
"""
import html
import json
import re
import sys
import urllib.request

from fiches_bateaux_import import RACINE, SOURCE, cle, slugifier

CACHE = RACINE / "cache/chantiers-t11/pages.json"
DATE = "2026-12-03"
MARQUE = "chantiers-t11"
ELAN = "https://www.elan-yachts.com/en/yacht-lines/"
ALUBAT = "https://alubat.com/en/sailboat-"
WQ = "https://www.wauquiez.com/en/"


def elan(nom, chemin, loa, coque, lwl, bau, tirants, dep, lest, air, gv, foc, arch):
    c = [("loa_m", "Length Overall", loa), ("hull_length_m", "Hull length", coque), ("lwl_m", "Length at waterline", lwl),
         ("beam_m", "Beam", bau), ("draft_min_m", *tirants[0]), ("draft_max_m", *tirants[1]),
         ("deplacement_kg", "Light displacement", dep), ("lest_kg", lest[0], lest[1]), ("tirant_air_m", air[0], air[1]),
         ("gv_m2", "Mainsail", gv), ("genoese_m2", "Jib", foc)]
    return (nom, "Elan Yachts", ELAN + chemin, c, arch, [])


def v(s):
    """Première valeur métrique d'une chaîne publiée (« 2.279 kg », « 13,98 m », « 20 t »)."""
    m = re.search(r"\d+(?:[ .,]\d{3})+(?=\s*kg)|\d+(?:[.,]\d+)?", s)
    x = m.group(0)
    if re.search(r"\d\s*kg\b", s):
        return float(re.sub(r"\D", "", x))
    x = float(x.replace(",", "."))
    return x * 1000 if re.search(r"\d\s*t\b", s) else x


H = "Humphreys Yacht Design"
FICHES = [
    elan("Elan E3", "e-line/elan-e3", "9.25 m", "9.25 m", "8,71 m", "3.22 m",
         (("Draft (option)", "1.50 m"), ("Draft (standard)", "2.15 m")), "4.290 kg", ("Ballast (standard)", "895 kg"),
         ("Air draft", "15.90 m"), "31.6 m²", "26.9 m²", ("Design", "Humphreys Yacht Design & Elan Design Team")),
    elan("Elan E4", "e-line/elan-e4", "10.60 m", "10.60 m", "10.10 m", "3.50 m",
         (("Draft (option)", "1.70 m"), ("Draft (option)", "2.35 m")), "5.420 kg", ("Ballast (standard)", "1.385 kg"),
         ("Air draft", "17.60 m"), "39.6 m²", "34.6 m²", ("Design", "Humphrys Yacht Design & Elan Design Team")),
    elan("Elan E5", "e-line/elan-e5", "11.96 m", "11.96 m", "11.26 m", "3.87 m",
         (("Draft (option)", "1.95 m"), ("Draft (standard)", "2.40 m")), "8.190 kg", ("Ballast (standard)", "2.700 kg"),
         ("Air draft", "19.75 m"), "52.16 m²", "38.77m²", ("Design", "Humphreys Yachs Design & Elan Design Team")),
    elan("Elan E6", "e-line/elan-e6", "15.30 m", "14.10 m", "13.68 m", "4.49 m",
         (("Draft (option)", "2.40 m"), ("Draft (option)", "2.95 m")), "11.250 kg", ("Ballast", "3.267 kg"),
         ("Air draft (incl. antenna)", "23.26 m"), "68.56 m²", "53.71 m²", ("Naval Architect", H)),
    elan("Elan GT5", "gt-line/elan-gt5", "13.20 m", "12.41 m", "11.58 m", "3.91 m",
         (("Draft (option)", "1.95 m"), ("Draft (option)", "2.45 m")), "8.970 kg", ("Ballast", "2.655 kg"),
         ("Air draft", "18.39 m"), "46.2 m²", "32.7 m²", ("Naval Achitect", H)),
    elan("Elan GT6", "gt-line/elan-gt6", "15.14 m", "14.325 m", "13.495 m", "4.49 m",
         (("Draft (option)", "1.99 m"), ("Draft (standard)", "2.45 m")), "13.340kg", ("Ballast", "3.900 kg"),
         ("Air draft", "21.9 m"), "62.6 m²", "51.14 m²", ("NAVAL ARCHITECT", "Humphreys Yachts Design")),
    ("OVNI 370", "Alubat", ALUBAT + "ovni-370/", [
        ("loa_m", "Length overall", "11.95 m"), ("hull_length_m", "Hull length", "11,40 m"),
        ("lwl_m", "Waterline length", "10,80 m"), ("beam_m", "Maximum beam", "3.99 m"),
        ("draft_min_m", "Draught", "0.92 m (centreboard up)"), ("draft_max_m", "Draught", "3.08 m (centreboard down)"),
        ("deplacement_kg", "Lightship displacement", "9,400 kg"), ("lest_kg", "Ballast weight", "3 000 kg"),
        ("tirant_air_m", "Air draft", "17 m"), ("voilure_pres_m2", "Upwind sail area", "67.5 m²")], None,
     ["La même fiche du chantier donne aussi « Light displacement : 9 800 kg »."]),
    ("OVNI 430", "Alubat", ALUBAT + "ovni-430/", [
        ("loa_m", "Overall length", "12,95 m"), ("hull_length_m", "Hull length", "12,30 m"),
        ("lwl_m", "Waterline length", "11,60 m"), ("beam_m", "Maximum beam", "4,36 m"),
        ("draft_min_m", "Draft – centreboard up", "1 m"), ("draft_max_m", "Draft – centreboard down", "3,45 m"),
        ("deplacement_kg", "Light displacement", "11 900 kg"), ("lest_kg", "Ballast weight", "3 400 kg"),
        ("tirant_air_m", "Air draft", "18,50 m"), ("voilure_pres_m2", "Upwind sail area (square-top mainsail)", "84 m² (91 m²)")],
     None, ["La même fiche du chantier donne aussi « Centreboard up : 0,98 m ».",
            "La même fiche du chantier donne aussi « Upwind sail area : 85 m² »."]),
    ("OVNI 490", "Alubat", ALUBAT + "ovni-490/", [
        ("loa_m", "Length overall:", "15.95 m"), ("hull_length_m", "Hull length", "14,90 m"),
        ("lwl_m", "Waterline length", "13,98 m"), ("beam_m", "Maximum beam:", "4.80 m"),
        ("draft_min_m", "Draft – centreboard up", "1 m"), ("draft_max_m", "Draft – centreboard down", "3,10 m"),
        ("deplacement_kg", "Lightship displacement:", "19,000 kg"), ("lest_kg", "Ballast weight", "5 400 kg"),
        ("tirant_air_m", "Air draft", "21,80 m"), ("voilure_pres_m2", "Upwind sail area:", "129 m2")],
     ("Designers", "Mortain/Mavrikios and CBA"),
     ["La même fiche du chantier donne aussi « Upwind sail area (square-top mainsail) : 121 m² (130 m²) »."]),
    ("OVNI 650", "Alubat", ALUBAT + "ovni-650/", [
        ("loa_m", "Overall length", "20,9 m"), ("hull_length_m", "Hull length", "19,80 m"),
        ("lwl_m", "Waterline length", "18,60 m"), ("beam_m", "Maximum beam", "5,90 m"),
        ("draft_min_m", "Draft – centreboard up", "1 m"), ("draft_max_m", "Draft – centreboard down", "4 m"),
        ("deplacement_kg", "Light displacement", "33 000 kg"), ("lest_kg", "Ballast weight", "11 000 kg"),
        ("tirant_air_m", "Air draft", "28 m"), ("voilure_pres_m2", "Upwind sail area (square-top mainsail)", "230 m²")],
     None, ["La même fiche du chantier donne aussi « Overall length : 21 m ».",
            "La même fiche du chantier donne aussi « Keel down : 3,90 m ; Keel up : 1,05 m ».",
            "La même fiche du chantier donne aussi « Upwind sail area : 225 m² »."]),
    ("Cigale 15 QR", "Alubat", ALUBAT + "cigale-15-qr/", [
        ("loa_m", "Overall length", "15,70 m"), ("hull_length_m", "Hull length", "14,50 m"),
        ("beam_m", "Maximum beam", "4,70 m"), ("draft_min_m", "Draught:", "Centreboard up: 1,62 m"),
        ("draft_max_m", "Draught:", "Centreboard down : 3.30 m"), ("deplacement_kg", "Light displacement", "12,500 kg"),
        ("lest_kg", "Ballast weight", "3,200 kg"), ("tirant_air_m", "Air draft", "21 m"),
        ("voilure_pres_m2", "Upwind sail area:", "140 m²"), ("gv_m2", "Mainsail (square-top mainsail)", "72 m²")],
     ("designed by", "Finot-Conq"), ["La même fiche du chantier donne aussi « Overall length : 15.00 m ».",
                                  "Selon le chantier, le premier exemplaire est en construction, mise à l’eau prévue au printemps 2027."]),
    ("Wauquiez Pilot Saloon 48e", "Wauquiez", WQ + "pilot-saloon-48e-en/", [
        ("loa_m", "LOA", "14.95 m"), ("lwl_m", "Waterline length", "12.75 m"), ("beam_m", "Beam", "4.61 m"),
        ("draft_min_m", "Draught (shoal / standard / deep)", "1.80 / 2.10 / 2.35 m"),
        ("draft_max_m", "Draught (shoal / standard / deep)", "2.35 m"),
        ("deplacement_kg", "Light displacement", "13.9 t"), ("voilure_pres_m2", "Upwind sail area", "104 m²")],
     ("Naval architect", "Berret-Racoupeau"), []),
    ("Wauquiez 55", "Wauquiez", WQ + "wauquiez-55-en/", [
        ("loa_m", "LOA / hull length", "17.58 m"), ("hull_length_m", "LOA / hull length", "16.40 m"),
        ("lwl_m", "Waterline length", "15.20 m"), ("beam_m", "Beam", "5.25 m"),
        ("draft_min_m", "Draught, lifting keel", "1.70–4.20 m"), ("draft_max_m", "Draught, lifting keel", "4.20 m"),
        ("deplacement_kg", "Displacement, light / loaded", "20 t / 25 t"),
        ("lest_kg", "Ballast, fixed / lifting keel", "4.95 t / 3.84 t"),
        ("voilure_pres_m2", "Upwind sail area (V01 / V02 / V03)", "164 / 157 / 169 m²")],
     ("Naval architect / interior design", "Marc Lombard"),
     ["La même fiche du chantier donne aussi « Draught, fixed keel : 2.40 m »."]),
]


def plat(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def relever():
    pages = {}
    for f in FICHES:
        q = urllib.request.Request(f[2], headers={"User-Agent": "Mozilla/5.0 (compatible; reader)"})
        t = urllib.request.urlopen(q, timeout=30).read().decode("utf-8", "replace")
        t = re.sub(r"(?s)<(script|style|svg)\b.*?</\1>", " ", t)
        pages[f[2]] = {"lignes": [x.strip() for x in html.unescape(re.sub(r"<[^>]+>", "\n", t)).replace("\xa0", " ").split("\n")
                                  if x.strip()], "consulte_le": DATE}
        print("lu", f[2])
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(pages, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def citer(texte, libelle, valeur):
    """« libellé : valeur » si la valeur suit le libellé de près dans la page ; sinon None."""
    i = 0
    lib, val = plat(libelle), plat(valeur)
    while True:
        i = texte.find(lib, i)
        if i < 0:
            return None
        if val in texte[i + len(lib): i + len(lib) + 140]:
            return f"{libelle.rstrip(' :')} : {valeur}"
        i += 1


def fiche(f, pages):
    nom, constructeur, url, cotes, arch, div = f
    texte = plat(" ".join(pages[url]["lignes"]))
    b = {"slug": slugifier(nom), "nom": nom, "constructeur": constructeur, "origine": "chantier",
         "releve_par": MARQUE, "genre": "monocoque"}
    sources = []

    def source(champ, citation):
        sources.append({"url": url, "champ": champ, "citation": citation, "consulte_le": pages[url]["consulte_le"]})

    for champ, libelle, valeur in cotes:
        c = citer(texte, libelle, valeur)
        if not c:
            raise SystemExit(f"{nom} : « {libelle} : {valeur} » introuvable dans {url}")
        # une plage ou une liste : la borne haute est la dernière valeur citée
        x = v(valeur)
        b[champ] = int(round(x)) if champ.endswith("_kg") else round(x, 3)
        source(champ, c)
    if arch:
        if plat(arch[1]) not in texte:
            raise SystemExit(f"{nom} : architecte « {arch[1]} » introuvable")
        a = re.sub(r"\s*&\s*Elan Design Team", " et Elan Design Team", arch[1])
        b["architecte"] = re.sub(r"Humphr(e)?ys Yach(t)?s? Design", H, a).replace(" and ", " et ")
        source("architecte", f"{arch[0]} : {arch[1]}")
    source("constructeur", "Titre de la page : " + pages[url]["lignes"][0])
    b.update(sources=sources, divergences=div, confiance="haute", releve_le=pages[url]["consulte_le"])
    return b


def main():
    if "--relever" in sys.argv:
        relever()
    pages = json.loads(CACHE.read_text(encoding="utf-8"))
    d = json.loads(SOURCE.read_text(encoding="utf-8"))
    base = [b for b in d["bateaux"] if b.get("releve_par") != MARQUE]
    images = {b["slug"]: b["images"] for b in d["bateaux"] if b.get("releve_par") == MARQUE and b.get("images")}
    cles = {cle(b["nom"]) for b in base}
    slugs = {b["slug"] for b in base}
    neuf = []
    for f in FICHES:
        b = fiche(f, pages)
        if b["slug"] in slugs or cle(b["nom"]) in cles:
            print("  déjà fiché", b["nom"])
            continue
        if b["slug"] in images:
            b["images"] = images[b["slug"]]
        slugs.add(b["slug"])
        neuf.append(b)
    print("fiches :", len(neuf))
    for b in neuf:
        print(" ", b["nom"], "|", b.get("architecte"), "|",
              {k: x for k, x in b.items() if k.endswith(("_m", "_kg", "_m2"))})
    if "--ecrire" in sys.argv:
        d["bateaux"] = base + neuf
        SOURCE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("écrit")


if __name__ == "__main__":
    main()
