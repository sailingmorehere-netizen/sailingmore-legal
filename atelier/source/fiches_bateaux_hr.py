#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Importeur : fiches techniques « Data sheet » du chantier Hallberg-Rassy (modèles actuels et anciens).

N'écrit aucun HTML (seul fiches_bateaux.py le fait). Lit cache/chantiers-hr/pages.json (relève GET du 01/12/2026).
Rejouable : seules les fiches `releve_par = hallberg-rassy` sont reconstruites (images conservées).
Une fiche déjà en place sous le même nom n'est pas doublée : seuls ses écarts avec le chantier sont ajoutés.
« Hull length » est une longueur de coque : jamais recopiée en longueur hors-tout.
    python3 scripts/fiches_bateaux_hr.py [--ecrire]
"""
import json
import re
import sys

from fiches_bateaux_import import RACINE, SOURCE, slugifier

CACHE = RACINE / "cache/chantiers-hr/pages.json"
DATE = "2026-12-01"
MARQUE = "hallberg-rassy"
# champ -> libellés publiés, par ordre de préférence (le premier présent donne la valeur)
LIBELLES = {
    "loa_m": r"Maximum length",
    "hull_length_m": r"Hull length( without bowsprit|, without bowsprit or davits| Mk I| \(without rudder\)| without overhangs)?",
    "lwl_m": r"Waterline at rest",
    "beam_m": r"Beam|Beam without rubrail|Beam, measured without rubbing strake|Beam, including rubbing strake|Beam with rubrail|Maximum total beam",
    "draft_min_m": r"(Draught|Draft), empty standard (boat|yacht)( \*)?",
    "deplacement_kg": r"Displacement, empty standard (boat|yacht)",
    "lest_kg": r"Keel weight(, appx)?",
    "tirant_air_m": r"(Air draft|Mast over water).*",
    "voilure_m2": r"(Standard sail area|Sail area)( standard)?( with( working)? (jib|genoajib))?(, standard (boat|rig))?|"
                  r"Standard sail area with genoajib|Sail area with 100 % working jib, sloop rig|Sail area with jib and battenless main",
}
UNITE = {"_kg": r"(tons?\b|[tT]\b|kg)", "_m2": r"(m²|m2)", "_m": r"(m)(?![²2a-z])"}


def mesure(texte, champ):
    suf = "_" + champ.rsplit("_", 1)[1]
    m = re.match(rf"(\d{{1,3}}(?: \d{{3}})+|\d+(?:[.,]\d+)?)\s*{UNITE[suf]}", texte)
    if not m:
        return None
    v = float(m.group(1).replace(" ", "").replace(",", "."))
    return v * 1000 if m.group(2).lower().startswith("t") else v


def bloc(lignes):
    """Les paires (libellé, valeur) du « data sheet »."""
    debut = next((i for i, x in enumerate(lignes) if re.search(r"(?i)^(?!files).+ data sheet$", x)), None)
    if debut is None:
        return []
    fin = next((i for i in range(debut, len(lignes)) if lignes[i].upper().startswith("FILES")), len(lignes))
    return [(lignes[i], lignes[i + 1]) for i in range(debut + 1, fin - 1)]


def fiche(url, page):
    paires = bloc(page["lignes"])
    modele = page["titre"].split("|")[0].strip()
    nom = modele if modele.lower().startswith("hallberg") else "Hallberg-Rassy " + modele
    nom = re.sub(r"(?i)^hallberg-rassy\s+", "Hallberg-Rassy ", nom)
    b = {"slug": slugifier(nom), "nom": nom, "constructeur": "Hallberg-Rassy", "origine": "chantier",
         "releve_par": MARQUE, "genre": "monocoque"}
    sources, div = [], []

    def source(champ, citation):
        sources.append({"url": url, "champ": champ, "citation": citation, "consulte_le": DATE})

    for champ, motif in LIBELLES.items():
        trouves = [(k, v) for k, v in paires if re.fullmatch(motif, k, re.I) and mesure(v, champ)]
        if champ in ("beam_m", "voilure_m2"):
            ordre = motif.split("|")
            trouves.sort(key=lambda kv: next(i for i, a in enumerate(ordre) if re.fullmatch(a, kv[0], re.I))
                         if champ == "beam_m" else 0)
        if not trouves:
            continue
        k, v = trouves[0]
        x = mesure(v, champ)
        b[champ] = int(round(x)) if champ.endswith("_kg") else round(x, 2)
        source(champ, f"{k} : {v}")
        # recoupement métrique / impérial de la même ligne
        lbs = re.search(r"(\d[\d ,]*)\s*lbs", v)
        if champ.endswith("_kg") and lbs:
            autre = float(re.sub(r"\D", "", lbs.group(1))) * .45359237
            if abs(autre - x) > .04 * x:
                div.append(f"La ligne « {k} » du chantier donne deux valeurs qui ne concordent pas : « {v} ».")
        for k2, v2 in trouves[1:]:
            if abs(mesure(v2, champ) - x) > .004 * x:
                div.append(f"La même fiche du chantier donne aussi « {k2} : {v2} ».")
    if "hull_length_m" in b:
        for k, v in paires:
            if k == "Hull length Mk II":
                div.append(f"La longueur de coque retenue est celle du Mk I ; le chantier donne aussi « {k} : {v} ».")
    if "draft_min_m" in b:
        etoile = next((x for x in page["lignes"] if x.startswith("*") and re.search(r"(?i)draf|draught", x)), "")
        b["tirant_position"] = "bateau standard à vide"
        if etoile:      # une option n'est pas une contradiction : elle se dit sur la ligne, pas dans les écarts
            b["tirant_position"] = "version standard à vide, une autre version existe"
    # garde-fous de proportions, comme les autres importeurs
    ref = b.get("loa_m") or b.get("hull_length_m")
    if not ref:
        return None, "aucune longueur"
    bornes = {"lwl_m": (.6 * ref, 1.005 * ref), "beam_m": (.18 * ref, .5 * ref), "draft_min_m": (.08 * ref, .3 * ref),
              "deplacement_kg": (2 * ref ** 3, 30 * ref ** 3), "tirant_air_m": (.8 * ref, 2.2 * ref),
              "voilure_m2": (.2 * ref ** 2, 1.2 * ref ** 2), "lest_kg": (0, .6 * b.get("deplacement_kg", 10 ** 9))}
    for champ, (lo, hi) in bornes.items():
        if champ in b and not lo <= b[champ] <= hi:
            cit = next(s["citation"] for s in sources if s["champ"] == champ)
            div.append(f"Valeur écartée, hors des proportions du bateau : « {cit} ».")
            del b[champ]
            sources = [s for s in sources if s["champ"] != champ]
    dims = [c for c in b if c.endswith(("_m", "_kg", "_m2"))]
    if len(dims) < 5:
        return None, f"moins de 5 cotes ({len(dims)})"
    for i, (k, v) in enumerate(paires):
        if re.fullmatch(r"(?i)design(ers?)?", k) and len(v) <= 90:
            b["architecte"] = re.sub(r",\s*(Sweden|Argentina)$", "", v).replace(" / ", ", ")
            source("architecte", f"{k} : {v}")
            break
    source("constructeur", "Titre de la page : " + page["titre"])
    b.update(sources=sources, divergences=list(dict.fromkeys(div)), confiance="haute", releve_le=DATE)
    return b, ""


def cle(nom):
    return re.sub(r"^hallbergrassy", "", slugifier(nom).replace("-", ""))


def main():
    d = json.loads(SOURCE.read_text(encoding="utf-8"))
    base = [b for b in d["bateaux"] if b.get("releve_par") != MARQUE]
    images = {b["slug"]: b["images"] for b in d["bateaux"] if b.get("releve_par") == MARQUE and b.get("images")}
    en_place = {cle(b["nom"]): b for b in base if b["constructeur"] == "Hallberg-Rassy"}
    slugs = {b["slug"] for b in base}
    neuf = []
    for url, page in json.loads(CACHE.read_text(encoding="utf-8")).items():
        b, r = fiche(url, page)
        if not b:
            print("  refus", r, url)
            continue
        old = en_place.get(cle(b["nom"]))
        if old:
            for champ, mot in (("loa_m", "longueur"), ("hull_length_m", "longueur de coque"), ("beam_m", "largeur"),
                               ("draft_min_m", "tirant d’eau"), ("deplacement_kg", "déplacement"), ("lest_kg", "lest")):
                ancien = old.get(champ) or (old.get("loa_m") if champ == "hull_length_m" else None)
                if champ in b and ancien and abs(ancien - b[champ]) > .03 * b[champ]:
                    cit = next(s["citation"] for s in b["sources"] if s["champ"] == champ)
                    t = f"Le chantier publie une autre valeur de {mot} : « {cit} » ({url}, consulté le {DATE})."
                    if t not in old["divergences"]:
                        old["divergences"].append(t)
                        print("  écart", old["slug"], t)
            print("  déjà fiché", b["nom"])
            continue
        if b["slug"] in slugs:
            print("  doublon", b["slug"])
            continue
        slugs.add(b["slug"])
        if b["slug"] in images:
            b["images"] = images[b["slug"]]
        neuf.append(b)
    print("fiches Hallberg-Rassy :", len(neuf))
    for b in neuf:
        print(" ", b["nom"], "|", b.get("architecte"), "|",
              {k: v for k, v in b.items() if k.endswith(("_m", "_kg", "_m2"))}, "| écarts", len(b["divergences"]))
    if "--ecrire" in sys.argv:
        d["bateaux"] = base + neuf
        SOURCE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("écrit")


if __name__ == "__main__":
    main()
