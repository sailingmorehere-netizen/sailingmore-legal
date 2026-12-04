#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Importeur : pages modèle de plusieurs chantiers, lues par une grille commune « libellé -> valeur » (tâche 83).

N'écrit aucun HTML (seul fiches_bateaux.py le fait). Seule une valeur qui suit un libellé connu et porte son unité
est lue ; la citation recopie le libellé et la valeur tels que la page les écrit. Ajoute seulement : une fiche
existante n'est jamais touchée. Rejouable : seules les fiches `releve_par = chantiers-t83` sont reconstruites.
Relève (GET seuls) : cache/f83_moisson.py -> cache/chantiers-t83/pages.json
    python3 scripts/fiches_bateaux_chantiers3.py [--ecrire]
"""
import json
import re
import sys
from collections import Counter

from fiches_bateaux_import import RACINE, SOURCE, cle, coherence, slugifier

CACHE = RACINE / "cache/chantiers-t83/pages.json"
MARQUE = "chantiers-t83"
LIBELLES = {
    "loa_m": r"length overall \(loa\)|loa \(including bowsprit\)|l\.?o\.?a\.?|length overall|length over all|overall length|length, ?overall|total length|longueur hors[- ]tout|length overall centre hull|loa \(incl\.? bow ?fitting\)|loa\(incl bow fitting\)|length o\.?a\.?",
    "hull_length_m": r"hull length \(lod\)|length of the hull|hull length|length of hull|longueur de coque|loh|l\.h\.|length hull",
    "lwl_m": r"length at waterline \(lwl\)|length of the waterline|l\.?w\.?l\.?|d\.?w\.?l\.?|water ?line length|water line length|length (at )?water ?line|length of waterline|longueur à la flottaison",
    "beam_m": r"beam \(max\)|broad over all|boa|beam|max(imum|\.)? beam|beam,? max(imum|\.)?|beam overall|overall beam|hull beam|beam sailing|width|largeur|bau maximum",
    "draft": r"draft - std|draught \(light\) std keel|draft|draught|water draft|draft \(standard\)|standard draft|standard draught|draft standard|draught standard|standard keel draught|draught \(light\)|draft \(light\)|tirant d.eau",
    "draft_bas": r"draft board down|draught board down|draft, ?(centreboard|daggerboards?|boards?) down|draft \(boards? down\)",
    "draft_haut": r"draft board up|draught board up|draft, ?(centreboard|daggerboards?|boards?) up|draft \(boards? up\)",
    "deplacement_kg": r"displacement - light|displacement|light(ship)? displacement|displacement \(light\)|displacement,? light(ship)?|light displacement[ \[(]*e[ec]+[\])]*|empty weight|lightship weight|light weight|displacement \(lightship\)|weight of standard dry boat ready to sail, excl\. extra equipment|déplacement( lège)?",
    "lest_kg": r"ballast - std|keel ballast|ballast|ballast weight|ballast, ?standard keel|ballast \(standard\)|keel weight|lest|poids du lest",
    "tirant_air_m": r"air draft|air draught|mast clearance|mast height above (water|dwl)|tirant d.air|air draft \(incl\.? antenna\)",
    "gv_m2": r"main|main sail for battensail, standardsize|main ?sail|main sail area|mainsail area|grand[- ]voile",
    "genoese_m2": r"jib|self[- ]tacking jib|genoa|foc|génois|solent",
    "voilure_pres_m2": r"upwind sail area|sail area,? upwind|upwind area|maximum upwind sail area|standard upwind sail area|surface de voilure au près",
    "voilure_m2": r"sail area|total sail area|standard sail area",
    "draft_prof": r"draft - deep",
    "spi_m2": r"asy spinnaker|spinnaker|asymm?etric(al)? spinnaker|asymm?etric spi",
}
MOTIFS = {c: re.compile(rf"(?:{m})", re.I) for c, m in LIBELLES.items()}
NOMBRE = r"\d{1,3}(?:[ .,’]\d{3})+(?![\d])|\d+(?:[.,]\d+)?"
METRE = re.compile(rf"((?:(?:{NOMBRE})\s*(?:/|–|-)\s*)*(?:{NOMBRE}))\s*(?:m|meters?|metres?|mtr)(?![a-z²2³])", re.I)
PIED = re.compile(r"(\d{1,3})\s*(?:'|’|′|ft)\s*(?:(\d{1,2})\s*(?:\"|”|″|''|’’|in))?")
MASSE = re.compile(rf"({NOMBRE})\s*(kgs?|tonnes?|tons?|t|mt|lbs?)(?![a-z])", re.I)
AIRE = re.compile(rf"({NOMBRE})\s*(m²|m2|sq\.? ?m|sqm|sq\.? ?ft|sqft|ft²|ft2)", re.I)


def decimal(s):
    return float(s.replace(" ", "").replace(",", "."))


def entier_groupe(s):
    """« 5.300 », « 26,681 », « 9.42 » : trois chiffres après chaque séparateur = milliers."""
    if re.fullmatch(r"\d{1,3}(?:[ .,’]\d{3})+", s):
        return float(re.sub(r"\D", "", s))
    return decimal(s)


def lire_valeur(champ, v):
    """Liste de valeurs métriques lues sans équivoque, sinon []."""
    if champ.endswith("_kg"):
        trouves = MASSE.findall(v)
        for unites, k in ((("kg", "kgs"), 1), (("t", "mt", "tonne", "tonnes"), 1000), (("lb", "lbs"), .45359237), (("ton", "tons"), 0)):
            for n, u in trouves:
                if u.lower() in unites and k:
                    x = entier_groupe(n) if k != 1000 else decimal(n) if re.fullmatch(r"\d+(?:[.,]\d+)?", n) else 0
                    return [x * k] if x else []
        return []
    if champ.endswith("_m2"):
        trouves = AIRE.findall(v)
        for metrique in (True, False):
            for n, u in trouves:
                if ("ft" not in u.lower()) == metrique:
                    x = entier_groupe(n) if re.fullmatch(r"\d{1,3}(?:[ .,]\d{3})+", n) and not metrique else decimal(n)
                    return [x if metrique else x * .09290304]
        return []
    out = []
    for m in METRE.finditer(v):
        out += [decimal(x) for x in re.split(r"\s*(?:/|–|-)\s*", m.group(1)) if re.fullmatch(r"\d+(?:[.,]\d+)?", x)]
    if not out:      # pages en pieds et pouces seulement
        r = PIED.match(v.strip())
        if r:
            out = [int(r.group(1)) * .3048 + int(r.group(2) or 0) * .0254]
    return out if champ.startswith("draft") else out[:1]


def paires(lignes):
    """(libellé, valeur) : « Libellé : valeur » sur une ligne, ou libellé seul suivi de sa valeur (et de son unité)."""
    for i, l in enumerate(lignes):
        if len(l) > 90:
            continue
        tete, _, queue = l.partition(":")
        suite = lignes[i + 1: i + 4]
        if suite and re.fullmatch(r"\(\d\)", suite[0]):      # appel de note entre le libellé et la valeur
            suite = suite[1:]
        v = queue.strip() or (suite[0] if suite else "")
        if re.search(r"\d ?m$", v) and len(suite) > 1 and suite[1] == "2":
            v += "²"
        if re.fullmatch(r"[\d.,]+", v) and len(suite) > 1 and re.fullmatch(r"(m|kg|m²|m2|t)", suite[1]):
            v += " " + suite[1]
        lib = re.sub(r"\s*\((m|kg|m2|m²|approx\.?|\*+)\)|\*+$", "", tete.strip(), flags=re.I).strip(" .:")
        if tete.strip().lower().startswith("l.") or tete.strip().lower().startswith("d.w"):
            lib = tete.strip().rstrip(" :")
        yield lib, v


def lire(lignes):
    val, cit, autres = {}, {}, {}
    for lib, v in paires(lignes):
        champ = next((c for c, m in MOTIFS.items() if m.fullmatch(lib)), None)
        if not champ or len(v) > 90:
            continue
        x = lire_valeur(champ, v)
        if not x or not all(n > 0 for n in x):
            continue
        citation = f"{lib} : {v}"
        if champ not in val:
            val[champ], cit[champ] = x, citation
        elif abs(val[champ][0] - x[0]) > .02 * val[champ][0] and champ not in autres:
            autres[champ] = citation
    return val, cit, autres


def nom_modele(chantier, url):
    s = [x for x in url.split("?")[0].split("/") if x][-1]
    if chantier == "Jeanneau":
        s = re.sub(r"^\d+-", "", s)
    s = re.sub(r"-\d\d-foot.*$", "", s)
    s = re.sub(r"-specifications$|-sailboat.*$|-foot-.*$|\.html$", "", s)
    mots = [m for m in s.split("-") if m]
    haut = {"jpk": "JPK", "rm": "RM", "cs": "CS", "mc": "MC", "ds": "DS", "fc": "FC", "gt": "GT", "mkii": "Mk II", "mkll": "Mk II",
            "mk": "Mk", "ii": "II", "iii": "III", "sq": "SQ", "ef": "EF", "cr": "CR", "xr": "XR", "xc": "XC", "db": "DB"}
    n = " ".join(haut.get(m, m.upper() if re.search(r"\d", m) and len(m) <= 4 else m.capitalize()) for m in mots)
    n = re.sub(r"^Clubswan ?(\d+)", r"ClubSwan \1", n)
    n = re.sub(r"^Swan ?(\d+)", r"Swan \1", n)
    n = re.sub(r"^RM(\d)", r"RM \1", n)
    n = re.sub(r"^Baycruiser", "BayCruiser", n)
    n = re.sub(r"^Bayraider", "BayRaider", n)
    prefixe = {"Excess": "Excess", "Contest": "Contest", "Jeanneau": "", "Nautitech": "Nautitech", "Privilège": "Privilège",
               "Amel": "Amel"}.get(chantier, "")
    if prefixe and not n.startswith(prefixe):
        n = f"{prefixe} {n}"
    if chantier in ("Bali", "Amel"):
        n = re.sub(r"(\d) (\d)\b", r"\1.\2", n)
    if chantier == "Sunbeam":
        n = re.sub(r"(\d\d) (\d)\b", r"\1.\2", n)
    if chantier == "X-Yachts":      # X5.6, X4.6 Mk II, Xc 47, Xr 41
        n = re.sub(r"^X ?(\d) (\d)\b", r"X\1.\2", n)
        n = re.sub(r"^X([CR]) ", lambda m: f"X{m.group(1).lower()} ", n)
    if chantier == "Spirit Yachts":
        n = n.replace(" Sy", " SY")
    if chantier == "Lagoon" and not n.startswith("Lagoon"):
        n = f"Lagoon {n}"
    if chantier == "Neel Trimarans" and not n.startswith("Neel"):
        n = f"Neel {n}"
    return n


def genre(chantier):
    if chantier in ("Lagoon", "Excess", "Bali", "Outremer", "Privilège", "Nautitech", "Outremer Gunboat"):
        return "catamaran"
    return "trimaran" if chantier in ("Dragonfly", "Neel Trimarans") else "monocoque"


CONSTRUCTEUR = {"Lagoon": "Lagoon Catamaran", "Excess": "Excess Catamarans", "Bali": "Bali Catamarans", "JPK": "JPK Composites",
                "Sunbeam": "Sunbeam Yachts", "Contest": "Contest Yachts", "Dragonfly": "Quorning Boats", "Faurby": "Faurby Yachts",
                "Outremer": "Outremer", "Arcona": "Arcona Yachts", "Privilège": "Privilège Marine", "Nautitech": "Nautitech Catamarans",
                "Amel": "Amel", "Moody": "Moody", "Nautor Swan": "Oy Nautor AB"}


def fiche(url, page):
    chantier, lignes = page["chantier"], page["lignes"]
    if chantier == "Outremer Gunboat":      # pages d'actualité, pas des pages modèle
        return None, "page d'actualité"
    if chantier == "Spirit Yachts":      # l'encadré « at a glance » écrit la valeur avant le libellé : on le saute
        debut = next((i for i, l in enumerate(lignes) if l.upper().startswith("SPECIFICATION &")), len(lignes))
        lignes = lignes[:1] + lignes[debut:]
    elif chantier == "JPK Composites" or chantier == "JPK":
        lignes = ["Length overall" if l == "Length" else l for l in lignes]
    val, cit, autres = lire(lignes)
    if chantier == "JPK" and "Length overall" in cit.get("loa_m", ""):
        cit["loa_m"] = cit["loa_m"].replace("Length overall", "Length")
    if "draft_haut" in val or "draft_bas" in val:
        for k in ("draft_haut", "draft_bas"):
            if k in val:
                val.setdefault("_tirants", []).extend(val.pop(k))
        c = " ; ".join(cit.pop(k) for k in ("draft_haut", "draft_bas") if k in cit)
        val.pop("draft", None)
        val["draft"], cit["draft"] = val.pop("_tirants"), c
    if "draft_prof" in val:
        v, c = val.pop("draft_prof"), cit.pop("draft_prof")
        if "draft" in val:
            val["draft"], cit["draft"] = val["draft"] + v, cit["draft"] + " ; " + c
    plat = {k: (v if k == "draft" else v[0]) for k, v in val.items()}
    loa = plat.get("loa_m") or plat.get("hull_length_m")
    if not loa or not 4 <= loa <= 55:
        return None, "longueur absente ou hors bornes"
    div = []
    coherence(plat, cit, div, loa, genre(chantier))
    if div:      # une cote hors proportions trahit souvent une page mal lue : la fiche entière attend
        return None, "cote hors proportions"
    if len(plat) < 5:
        return None, "moins de 5 cotes"
    nom = nom_modele(chantier, url)
    if chantier == "Baltic Yachts":      # le titre de la page porte le nom exact
        nom = re.sub(r"\s*[–-]\s*REFIT$", "", page["lignes"][0].split("|")[0].strip())
        if nom.isupper():
            nom = " ".join(m if re.search(r"\d", m) else m.capitalize() for m in nom.split())
    # le numéro du modèle doit être sur la page : sinon l'adresse ne décrit pas ce bateau
    b = {"slug": slugifier(nom), "nom": nom, "constructeur": CONSTRUCTEUR.get(chantier, chantier), "origine": "chantier",
         "releve_par": MARQUE, "genre": genre(chantier)}
    sources = []

    def source(champ, citation):
        sources.append({"url": url, "champ": champ, "citation": citation, "consulte_le": page["consulte_le"]})

    for champ, v in plat.items():
        if champ == "draft":
            lo, hi = min(v), max(v)
            b["draft_min_m"] = round(lo, 2)
            source("draft_min_m", cit[champ])
            if hi - lo > .01:
                b["draft_max_m"] = round(hi, 2)
                source("draft_max_m", cit[champ])
        else:
            b[champ] = int(round(v)) if champ.endswith("_kg") else round(v, 2)
            source(champ, cit[champ])
    for champ, citation in autres.items():
        if champ in cit and not champ.startswith("draft"):
            div.append(f"La même fiche du chantier donne aussi « {citation} ».")
    source("constructeur", "Titre de la page : " + lignes[0][:150])
    b.update(sources=sources, divergences=div[:4], confiance="moyenne", releve_le=page["consulte_le"])
    return b, ""


# pages écartées après lecture du tableau de contrôle (adresse -> motif)
ECARTEES: dict = {}
# nom corrigé quand l'adresse ne suffit pas (adresse -> nom)
NOMS: dict = {}


def cles(b):
    k = cle(b["nom"])
    c = cle(b.get("constructeur") or "").replace("yachts", "").replace("catamaran", "")
    return {k, k.replace(c, "", 1) if c and k.startswith(c) else c + k}


def construire():
    pages = json.loads(CACHE.read_text(encoding="utf-8"))
    d = json.loads(SOURCE.read_text(encoding="utf-8"))
    base = [b for b in d["bateaux"] if b.get("releve_par") != MARQUE]
    images = {b["slug"]: b["images"] for b in d["bateaux"] if b.get("releve_par") == MARQUE and b.get("images")}
    vus = {k for b in base for k in cles(b)} | {cle(b["slug"]) for b in base}
    slugs = {b["slug"] for b in base}
    neuf, raisons, empreintes = [], Counter(), set()
    # l'anglais avant le danois ; l'adresse la plus courte d'abord
    for url in sorted(pages, key=lambda u: ("/da/" in u, len(u), u)):
        if url in ECARTEES:
            raisons["écartée à la lecture"] += 1
            continue
        b, r = fiche(url, pages[url])
        if not b:
            raisons[f"{pages[url]['chantier']} : {r}"] += 1
            continue
        if url in NOMS:
            b["nom"], b["slug"] = NOMS[url], slugifier(NOMS[url])
        e = (b["constructeur"],) + tuple(b.get(k) for k in ("loa_m", "beam_m", "deplacement_kg", "draft_min_m", "lest_kg"))
        if cles(b) & vus or b["slug"] in slugs or e in empreintes or not b["slug"]:
            raisons["déjà fiché ou doublon"] += 1
            continue
        vus |= cles(b)
        slugs.add(b["slug"])
        empreintes.add(e)
        if b["slug"] in images:
            b["images"] = images[b["slug"]]
        neuf.append(b)
    neuf.sort(key=lambda b: b["slug"])
    return d, base, neuf, raisons


def main():
    d, base, neuf, raisons = construire()
    print("fiches :", len(neuf), "| refusées :", dict(raisons))
    print(Counter(b["constructeur"] for b in neuf))
    if "--ecrire" in sys.argv:
        d["bateaux"] = base + neuf
        SOURCE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("écrit")
        return
    for b in neuf:
        print(f"{b['nom']} | " + " ".join(f"{k.rsplit('_', 1)[0]}={b[k]}" for k in
              ("loa_m", "hull_length_m", "lwl_m", "beam_m", "draft_min_m", "draft_max_m", "deplacement_kg", "lest_kg", "tirant_air_m",
               "gv_m2", "genoese_m2", "voilure_pres_m2", "voilure_m2") if k in b) + (" DIV" if b["divergences"] else "")
              + " | " + b["sources"][0]["url"].split("//")[1])


if __name__ == "__main__":
    main()
