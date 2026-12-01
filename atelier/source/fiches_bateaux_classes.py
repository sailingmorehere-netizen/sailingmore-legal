#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Les 20 classes du lexique (tâche 41, 01/12/2026) : ajoute leurs fiches à site/bateaux-fiches.json
et pose le champ `fiche` sur l'entrée correspondante de lexique.json.

N'écrit aucun HTML. Source : textes Wikipédia mis en cache dans cache/t41/ (relève GET du 01/12/2026).
Chaque citation est extraite du cache : si elle n'y est plus, le script s'arrête (rien n'est inventé).
    python3 scripts/fiches_bateaux_classes.py
"""
import json
import re
import urllib.parse
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
FICHES = RACINE / "projets/sailingmore/site/bateaux-fiches.json"
LEXIQUE = RACINE / "projets/sailingmore/lexique.json"
CACHE = RACINE / "cache/t41"
DATE = "2026-12-01"


def L(champ):          # ligne d'encadré « | champ = … »
    return r"\|\s*%s\s*=[^\n]*?(?=<ref|\n|$)" % champ


# cle : (cache, nom, genre, constructeur, architecte, année, {champ: (valeur, motif[, borne])})
K = {
 "optimist": ("optimist", "Optimist", "monocoque", None, None, None, {
    "loa_m": (2.36, L("loa")), "lwl_m": (2.18, L("lwl")), "beam_m": (1.12, L("beam")),
    "draft_min_m": (0.13, L("draft")), "draft_max_m": (0.84, L("draft")),
    "poids_coque_kg": (35, L("hull_weight")), "gv_m2": (3.25, L("mainsail_area"))}),
 "ilca": ("ilca", "ILCA", "monocoque", None, "Bruce Kirby, Ian Bruce", (1969, L("year")), {
    "loa_m": (4.23, L("loa")), "lwl_m": (3.81, L("lwl")), "beam_m": (1.37, L("beam")),
    "draft_max_m": (0.79, L("draft")), "poids_coque_kg": (59, L("hull_weight")), "gv_m2": (7.06, L("mainsail_area"))}),
 "420": ("420", "420", "monocoque", None, "Christian Maury", (1959, L("year")), {
    "loa_m": (4.20, L("loa")), "beam_m": (1.63, L("beam")), "draft_max_m": (0.97, L("draft")),
    "deplacement_kg": (100, L("displacement")), "poids_coque_kg": (80, L("hull_weight")),
    "gv_m2": (7.45, L("mainsail_area")), "genoese_m2": (2.8, L("jib_area")), "spi_m2": (8.83, L("spinnaker_area"))}),
 "470": ("470", "470", "monocoque", None, "André Cornu", (1963, L("year")), {
    "loa_m": (4.70, L("loa")), "lwl_m": (4.40, L("lwl")), "beam_m": (1.69, L("beam")),
    "draft_min_m": (0.15, L("draft")), "draft_max_m": (0.97, L("draft")), "poids_coque_kg": (120, L("hull_weight")),
    "gv_m2": (9.12, L("mainsail_area")), "genoese_m2": (3.58, L("jib_area")), "spi_m2": (13, L("spinnaker_area"))}),
 "49er": ("49er", "49er", "monocoque", None, "Julian Bethwaite", None, {
    "loa_m": (4.88, L("loa")), "beam_m": (2.74, r"with wings:<br />\{\{convert\|2743[^}]*\}\}"),
    "draft_max_m": (1.45, L("draft")), "poids_coque_kg": (94, L("hull_weight")),
    "voilure_pres_m2": (19.97, L("upwind_sail_area")), "spi_m2": (37.16, L("spinnaker_area"))}),
 "29er": ("29er", "29er", "monocoque", None, "Julian Bethwaite", None, {
    "loa_m": (4.40, L("loa")), "beam_m": (1.70, L("beam")), "poids_coque_kg": (74, L("hull_weight")),
    "voilure_pres_m2": (13.19, L("upwind_sail_area")), "spi_m2": (16.83, L("spinnaker_area"))}),
 "finn": ("finn", "Finn", "monocoque", None, None, None, {
    "loa_m": (4.50, L("loa")), "lwl_m": (4.34, L("lwl")), "beam_m": (1.47, L("beam")), "draft_min_m": (0.17, L("draft")),
    "poids_coque_kg": (107, L("hull_weight")), "gv_m2": (10.6, L("mainsail_area"))}),
 "nacra-17": ("nacra-17", "Nacra 17", "catamaran", None, "Morrelli & Melvin, Nacra Sailing", (2011, L("year")), {
    "hull_length_m": (5.25, L("loh")), "beam_m": (2.59, L("beam")), "deplacement_kg": (141, L("displacement")),
    "gv_m2": (14.65, L("mainsail_area")), "genoese_m2": (4.0, L("jib_area")), "spi_m2": (19.5, L("gennaker_area"))}),
 "star": ("star", "Star", "monocoque", None, "Francis Sweisguth", (1910, L("year")), {
    "loa_m": (6.92, L("loa")), "lwl_m": (4.72, L("lwl")), "beam_m": (1.73, L("beam")), "draft_min_m": (1.02, L("draft")),
    "poids_coque_kg": (671, L("hull_weight"), "≥"), "gv_m2": (20.5, L("mainsail_area")), "genoese_m2": (6.0, L("jib_area"))}),
 "moth": ("moth", "Moth", "monocoque", None, None, None, {
    "loa_m": (4.36, L("loa")), "lwl_m": (3.36, L("lwl")), "beam_m": (2.25, L("beam")),
    "voilure_m2": (8.25, L("total_sail_area"))}),
 "dragon": ("dragon", "Dragon", "monocoque", None, "Johan Anker", (1929, L("year")), {
    "loa_m": (8.90, L("loa")), "lwl_m": (5.66, L("lwl")), "beam_m": (1.95, L("beam")), "draft_min_m": (1.20, L("draft")),
    "poids_coque_kg": (1700, L("hull_weight")), "gv_m2": (16.0, L("mainsail_area")), "genoese_m2": (11.7, L("jib_area")),
    "spi_m2": (23.6, L("spinnaker_area"))}),
 "soling": ("soling", "Soling", "monocoque", None, "Jan Herman Linge", (1964, L("year")), {
    "loa_m": (8.17, L("loa"), "≥"), "lwl_m": (6.10, L("lwl")), "beam_m": (1.90, L("beam")), "draft_min_m": (1.30, L("draft")),
    "deplacement_kg": (1035, L("displacement"), "≥"), "lest_kg": (570, L("ballast"), "≥"),
    "gv_m2": (15.6, L("mainsail_area")), "genoese_m2": (8.1, L("jib_area"))}),
 "tp52": ("tp52", "TP52", "monocoque", None, None, None, {
    "hull_length_m": (15.85, r"maximum hull length of [^,]*", "≤"), "beam_m": (4.30, r"beam width of [^,]*", "≤"),
    "draft_max_m": (3.50, r"keel draft of .*?(?= and spinnaker)", "≤"),
    "deplacement_kg": (6975, r"minimum total weight of [^}]*\}\}", "≥"),
    "lest_kg": (3800, r"maximum keel bulb weight of [^}]*\}\}", "≤")}),
 "figaro": ("figaro", "Figaro Bénéteau 3", "monocoque", "Bénéteau", "Van Peteghem/Lauriot-Prevost", (2018, L("year")), {
    "loa_m": (10.89, L("loa")), "hull_length_m": (9.75, L("loh")), "lwl_m": (9.46, L("lwl")), "beam_m": (3.48, L("beam")),
    "draft_max_m": (2.50, L("draft")), "deplacement_kg": (3175, L("displacement")), "lest_kg": (1111, L("ballast")),
    "gv_m2": (39.48, L("mainsail_area")), "genoese_m2": (30.47, L("jib_area"))}),
 "class40": ("class40", "Class40", "monocoque", None, None, (2004, L("year")), {
    "hull_length_m": (12.19, L("loh"), "≤"), "beam_m": (4.50, L("beam"), "≤"), "draft_max_m": (3.00, L("draft"), "≤"),
    "deplacement_kg": (4580, L("displacement"), "≥"), "voilure_pres_m2": (115, L("upwind_sail_area"), "≤")}),
 "imoca": ("imoca", "IMOCA", "monocoque", None, None, None, {
    "hull_length_m": (18.29, L("loh")), "beam_m": (5.85, r"The max beam is 5,85 m", "≤"),
    "draft_max_m": (4.50, r"maximum \[\[Draft \(hull\)\|draft\]\] of \{\{convert\|4\.5\|m\|ft\}\}", "≤")}),
 "mini-650": ("fr-Classe_Mini", "Mini 6.50", "monocoque", None, None, None, {
    "hull_length_m": (6.50, L("longueur"), "≤"), "beam_m": (3.00, L("largeur"), "≤"),
    "draft_max_m": (2.00, L("tirant d'eau"), "≤"), "tirant_air_m": (12.0, L("tirant d'air"), "≤")}),
 "ultim": ("fr-Classe_Ultim" if (CACHE / "fr-Classe_Ultim.json").exists() else "ultim", "Ultim", "trimaran", None, None, None, {
    "loa_m": (32.0, L("longueur hors tout"), "≤"), "beam_m": (23.0, L("largeur"), "≤"),
    "tirant_air_m": (38.4, L("tirant d'air"), "≤")}),
 "maxi-trimaran": ("maxi-trimaran", "Maxi-trimaran", "trimaran", "CDK & JMV", "VPLP", None, {
    "loa_m": (40.0, L("length")), "beam_m": (23.0, L("beam")), "draft_max_m": (5.80, L("draft")),
    "deplacement_kg": (23000, L("displacement")), "voilure_m2": (720, L("sail"))}),
 "hydroptere": ("fr-L'Hydroptère", "Hydroptère", "trimaran", None, None, None, {
    "loa_m": (18.24, L("longueur")), "beam_m": (24.0, L("largeur")), "deplacement_kg": (7000, L("déplacement")),
    "voilure_m2": (400, L("surface de voilure"))}),
}


def fiche(cle, spec):
    nom_cache, nom, genre, constructeur, architecte, annee, cotes = spec
    d = json.loads((CACHE / f"{nom_cache}.json").read_text(encoding="utf-8"))
    langue = "fr" if nom_cache.startswith("fr-") or nom_cache == "ultim" else "en"
    url = (f"https://{langue}.wikipedia.org/w/index.php?title=" + urllib.parse.quote(d["titre"].replace(" ", "_"))
           + f"&oldid={d['revid']}")
    texte = re.sub(r"<!--.*?-->", "", d["txt"], flags=re.S)

    def cite(champ, motif):
        r = re.search(motif, texte, re.I)
        if not r:
            raise SystemExit(f"{cle} : citation introuvable pour {champ} ({motif})")
        return {"url": url, "champ": champ, "citation": re.sub(r"\s+", " ", r.group(0)).strip()[:220],
                "consulte_le": DATE}
    b = {"slug": cle, "nom": nom, "constructeur": constructeur or "", "origine": "classe", "genre": genre}
    sources, bornes = [], {}
    for champ, v in cotes.items():
        b[champ] = v[0]
        sources.append(cite(champ, v[1]))
        if len(v) > 2:
            bornes[champ] = v[2]
    if architecte:
        b["architecte"] = architecte
    if annee:
        b["production_debut"] = annee[0]
        sources.append(cite("production_debut", annee[1]))
    if bornes:
        b["bornes"] = bornes
    divergences = []
    if cle == "49er":
        divergences = ["La largeur affichée est celle avec les ailes ; sans les ailes, la source donne 1,75 m."]
    b.update(sources=sources, divergences=divergences, confiance="moyenne", releve_le=DATE)
    return b


def main():
    d = json.loads(FICHES.read_text(encoding="utf-8"))
    base = [b for b in d["bateaux"] if b.get("origine") != "classe"]
    neuf = [fiche(k, v) for k, v in K.items()]
    doublons = {b["slug"] for b in base} & set(K)
    if doublons:
        raise SystemExit(f"slugs déjà pris : {doublons}")
    d["bateaux"] = base + neuf
    FICHES.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    brut = LEXIQUE.read_text(encoding="utf-8")
    lex = json.loads(brut)
    n = 0
    for th in lex["themes"]:
        if th["cle"] == "types-de-bateaux":
            for t in th["termes"]:
                if t["cle"] in K:
                    t["fiche"] = f"bateaux/{t['cle']}.html"
                    n += 1
    retrait = len(re.match(r"\{\n( *)", brut).group(1)) if re.match(r"\{\n( *)", brut) else None
    LEXIQUE.write_text(json.dumps(lex, ensure_ascii=False, indent=retrait) + "\n", encoding="utf-8")
    print(len(neuf), "fiches de classe ·", n, "entrées du lexique reliées")


if __name__ == "__main__":
    main()
