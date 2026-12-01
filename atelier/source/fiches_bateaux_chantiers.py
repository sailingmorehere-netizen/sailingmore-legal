#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Importeur : ajoute à site/bateaux-fiches.json les modèles dont le chantier publie la fiche technique.

N'écrit aucun HTML (seul fiches_bateaux.py le fait). Ajoute seulement : une fiche existante n'est jamais touchée.
Lit le cache cache/chantiers-t18/pages.json (relève : scripts_nuit/t18_collecte.py, GET seuls).
Seuil : nom + constructeur + 5 cotes physiques distinctes (le tirant d'eau compte une fois).
    python3 scripts/fiches_bateaux_chantiers.py [--ecrire]
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from fiches_bateaux_import import RACINE, SOURCE, slugifier

CACHE = RACINE / "cache/chantiers-t18/pages.json"
DATE = "2026-11-30"

# libellé publié (minuscules) -> champ ; « tirant » regroupe les versions de quille
LIBELLES = {
    "length overall": "loa_m", "length over all": "loa_m", "loa (including bowsprit)": "loa_m", "loa": "loa_m",
    "hull length": "hull_length_m", "length hull": "hull_length_m",
    "waterline length": "lwl_m", "length waterline": "lwl_m",
    "beam overall": "beam_m", "hull beam": "beam_m", "beam of hull": "beam_m", "beam (max)": "beam_m", "beam": "beam_m",
    "draught min": "tirant", "draught max": "tirant", "draught standard": "tirant", "draught option": "tirant",
    "draft - shallow": "tirant", "draft - std": "tirant", "draft - deep": "tirant", "draft": "tirant",
    "standard keel draught": "tirant",
    "lightship displacement": "deplacement_kg", "displacement unloaded": "deplacement_kg",
    "displacement - light": "deplacement_kg", "displacement standard": "deplacement_kg", "displacement": "deplacement_kg",
    "ballast standard": "lest_kg", "ballast - std": "lest_kg",
    "air draught max": "tirant_air_m", "air draft (not including windex)": "tirant_air_m", "air draft": "tirant_air_m",
    "sail area total (standard)": "voilure_m2", "mainsail (standard)": "gv_m2", "mainsail area": "gv_m2",
}


def mesure(texte, champ):
    """Valeur métrique d'une ligne (« 4.3 m », « 12m », « 2.279 kg », « 6 864 kg », « 90,5 m² ») ou None."""
    t = texte.replace("\xa0", " ").strip()
    if champ.endswith("_kg"):
        m = re.fullmatch(r"(\d{1,3}(?:[ .,]\d{3})+|\d+)\s*[Kk][Gg]", t)
        return float(re.sub(r"\D", "", m.group(1))) if m else None
    unite = r"(?:m²|m2|m)" if champ == "gv_m2" else r"(?:m²|m2)" if champ.endswith("_m2") else r"m"
    m = re.fullmatch(rf"(\d+(?:[.,]\d+)?)\s*{unite}", t)
    return float(m.group(1).replace(",", ".")) if m else None


def depart(lignes, marque):
    if marque == "dufour":
        i = next((i for i, x in enumerate(lignes) if x == "Technical information"), None)
        return None if i is None else i + 1
    return next((i for i, x in enumerate(lignes) if x.lower() in ("length overall", "length over all", "loa (including bowsprit)")), None)


def relever(lignes, marque):
    """{champ: [(valeur, citation)]} du premier bloc technique de la page ; les colonnes et carrousels suivants sont ignorés."""
    i = depart(lignes, marque)
    out, vus, vide = {}, set(), 0
    if i is None:
        return out
    while i < len(lignes) - 1 and vide < 12:
        lib = lignes[i].lower()
        if lib in vus:                      # un libellé qui revient = autre bateau
            break
        champ = LIBELLES.get(lib)
        if champ:
            vus.add(lib)
            cible = "draft_min_m" if champ == "tirant" else champ
            for j in (i + 1, i + 2):
                if j >= len(lignes) or lignes[j].lower() in LIBELLES:
                    break
                v = mesure(lignes[j], cible)
                if v:
                    out.setdefault(champ, []).append((v, f"{lignes[i]} : {lignes[j]}"))
                    break
            vide = 0
        else:
            vide += 1
        if marque in ("beneteau", "jeanneau") and re.match(r"(?i)(ce |download|inventaire|compare$|explore)", lignes[i]):
            break
        i += 1
    return out


def identite(url, page):
    dom = url.split("/")[2]
    h1 = page["h1"].strip()
    if "beneteau" in dom:
        return "beneteau", "Bénéteau", "Bénéteau " + h1
    if "jeanneau" in dom:
        return "jeanneau", "Jeanneau", h1
    if "dufour" in dom:
        return "dufour", "Dufour Yachts", re.sub(r"^Sailboat\s+", "", h1)
    if "bavaria" in dom:
        n = re.sub(r"\s*-\s*Data and Options$", "", h1)
        n = n.replace("BAVARIA", "").replace("CRUISER", "Cruiser").strip()
        return "bavaria", "Bavaria Yachts", "Bavaria " + n
    n = page["titre"].split("|")[0].strip().replace("Mkll", "MkII")
    return "x", "X-Yachts", n if re.match(r"X-", n) else "X-Yachts " + n


def cle(nom):
    k = slugifier(nom).replace("-", "")
    return re.sub(r"^(jeanneau(?!yachts)|beneteau|dufour(?=[a-z])|xyachts)", "", k)


# nom publié du modèle récent -> même bateau déjà fiché sous un autre nom (comparé à la main)
DEJA = {"Sun Fast 30 One Design": "sun-fast-30-one-design", "Sun Odyssey 410": "sun-odyssey-410"}


def fiche(url, page):
    marque, constructeur, nom = identite(url, page)
    rel = relever(page["lignes"], marque)
    loa = rel.get("loa_m", [(0, "")])[0][0]
    if not 3 <= loa <= 30:
        return None, "aucune cote lisible dans la page"
    b = {"slug": slugifier(nom), "nom": nom, "constructeur": constructeur, "origine": "chantier", "genre": "monocoque"}
    sources, div = [], []

    def poser(champ, v, citation):
        b[champ] = int(round(v)) if champ.endswith("_kg") else round(v, 2)
        sources.append({"url": url, "champ": champ, "citation": citation, "consulte_le": DATE})

    bornes = {"hull_length_m": (.7 * loa, 1.005 * loa), "lwl_m": (.7 * loa, 1.005 * loa), "beam_m": (.15 * loa, .6 * loa),
              "deplacement_kg": (.5 * loa ** 3, 30 * loa ** 3), "tirant_air_m": (.8 * loa, 2.5 * loa),
              "voilure_m2": (.2 * loa ** 2, 2 * loa ** 2), "gv_m2": (.1 * loa ** 2, 1.5 * loa ** 2)}
    for champ, vals in rel.items():
        if champ == "tirant":
            ok = [x for x in vals if .08 <= x[0] <= min(.4 * loa, 5)]
            for v, c in vals:
                if (v, c) not in ok:
                    div.append(f"Valeur écartée (tirant d’eau), hors des proportions du bateau : « {c} ».")
            if ok:
                lo, hi = min(ok), max(ok)
                poser("draft_min_m", *lo)
                if hi[0] - lo[0] > .01:
                    poser("draft_max_m", *hi)
            continue
        v, c = vals[0]
        if champ in bornes and not bornes[champ][0] <= v <= bornes[champ][1]:
            div.append(f"Valeur écartée ({champ}), hors des proportions du bateau : « {c} ».")
            continue
        poser(champ, v, c)
    if "lest_kg" in b and b["lest_kg"] >= .6 * b.get("deplacement_kg", 10 ** 9):
        div.append(f"Lest de {b.pop('lest_kg')} kg écarté : trop proche du déplacement.")
        sources = [s for s in sources if s["champ"] != "lest_kg"]
    if any(c.startswith("LOA (including bowsprit)") for _, c in rel.get("loa_m", [])):
        div.append("La longueur hors-tout publiée par le chantier comprend le bout-dehors.")
    if marque == "dufour":
        # le bandeau de la page redonne les mêmes cotes : un écart se signale, il ne bloque pas
        L = page["lignes"]
        for lib, champ in (("Length overall", "loa_m"), ("Hull beam", "beam_m"), ("Draft", "draft_min_m"),
                           ("Displacement unloaded", "deplacement_kg")):
            debut = L.index("Version") if "Version" in L else len(L)
            for i in range(debut, len(L) - 2):
                if L[i] == lib and re.fullmatch(r"\d+(\.\d+)?", L[i + 1]) and L[i + 2].lower() in ("m", "kg"):
                    v = float(L[i + 1])
                    if champ in b and abs(v - b[champ]) > .005 * b[champ]:
                        div.append(f"La même page donne aussi « {lib} : {L[i + 1]} {L[i + 2]} ».")
                    break
    dims = {c for c in b if c.endswith(("_m", "_kg", "_m2"))} - ({"draft_max_m"} if "draft_min_m" in b else set())
    if len(dims) < 5:
        return None, f"moins de 5 cotes ({len(dims)})"
    sources.append({"url": url, "champ": "constructeur", "citation": "Titre de la page : " + page["titre"].split("|")[0].strip(),
                    "consulte_le": DATE})
    b.update(sources=sources, divergences=list(dict.fromkeys(div)), confiance="haute", releve_le=DATE)
    return b, ""


def main():
    d = json.loads(SOURCE.read_text(encoding="utf-8"))
    # `releve_par` marque les fiches d'un autre importeur (fiches_bateaux_hr.py) : on ne les reconstruit pas
    ici = lambda b: b.get("origine") == "chantier" and not b.get("releve_par")
    base = [b for b in d["bateaux"] if not ici(b)]
    anciens = {b["slug"]: b for b in d["bateaux"] if ici(b)}
    slugs = {b["slug"]: b for b in base}
    cles = {}
    for b in base:
        cles.setdefault(cle(b["nom"]), []).append(b)
    neuf, raisons = [], Counter()
    for url, page in sorted(json.loads(CACHE.read_text(encoding="utf-8")).items()):
        b, r = fiche(url, page)
        if not b:
            raisons[r] += 1
            print("  refus", r, url)
            continue
        homonymes = cles.get(cle(b["nom"]), []) + ([slugs[b["slug"]]] if b["slug"] in slugs else [])
        # même nom et même longueur à 2 % : même bateau, la fiche en place reste
        meme = [x for x in homonymes if x.get("loa_m") and (abs(x["loa_m"] - b["loa_m"]) <= .02 * b["loa_m"]
                or abs(x["loa_m"] - b.get("hull_length_m", 0)) <= .02 * b["loa_m"])]
        if meme or DEJA.get(b["nom"]) in slugs:
            raisons["déjà fiché"] += 1
            print("  déjà fiché", b["nom"], b["loa_m"], [(x["slug"], x["loa_m"]) for x in meme])
            continue
        if homonymes:       # même nom, autre bateau : le modèle publié aujourd'hui par le chantier est distingué
            b["nom"] += " (modèle 2026)"
            b["slug"] += "-2026"
        if b["slug"] in slugs:
            raisons["doublon"] += 1
            continue
        slugs[b["slug"]] = b
        if anciens.get(b["slug"], {}).get("images"):
            b["images"] = anciens[b["slug"]]["images"]
        neuf.append(b)
    print("fiches chantier :", len(neuf), "| refusées :", dict(raisons))
    for b in neuf:
        print(" ", b["nom"], "|", {k: v for k, v in b.items() if k.endswith(("_m", "_kg", "_m2"))}, "| écarts", len(b["divergences"]))
    if "--ecrire" in sys.argv:
        d["bateaux"] = base + neuf
        SOURCE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("écrit")


if __name__ == "__main__":
    main()
