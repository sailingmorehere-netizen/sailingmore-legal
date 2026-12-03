#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Importeur : ajoute à site/bateaux-fiches.json les voiliers relevés sur en.wikipedia (infobox).

N'écrit aucun HTML (seul fiches_bateaux.py le fait). Ajoute seulement : une fiche existante n'est jamais touchée.
Rejouable : les fiches `origine = wikipedia-en` sont reconstruites depuis le cache, images conservées.
Seuil : nom + constructeur + 5 cotes physiques distinctes (le tirant d'eau compte une fois).
    python3 scripts/fiches_bateaux_import.py [--ecrire]
"""
import html, json, re, sys, unicodedata, urllib.parse
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "projets/sailingmore/site/bateaux-fiches.json"
CACHE = RACINE / "cache/bx-wiki/pages.json"
DATE = "2026-11-30"

LONG = {"ft": .3048, "foot": .3048, "feet": .3048, "m": 1.0, "in": .0254, "inch": .0254, "inches": .0254, "cm": .01, "mm": .001, "metres": 1.0, "meters": 1.0}
MASSE = {"lb": .45359237, "lbs": .45359237, "kg": 1.0, "t": 1000.0, "tonne": 1000.0, "tonnes": 1000.0, "LT": 1016.047, "long ton": 1016.047, "ST": 907.185, "pounds": .45359237}
AIRE = {"sqft": .09290304, "sq ft": .09290304, "ft2": .09290304, "ft²": .09290304, "m2": 1.0, "m²": 1.0, "sqm": 1.0, "sq m": 1.0}
# paramètre d'infobox -> (champ, unités)
CHAMPS = {"loa": ("loa_m", LONG), "loh": ("hull_length_m", LONG), "lwl": ("lwl_m", LONG), "beam": ("beam_m", LONG),
          "draft": ("draft", LONG), "displacement": ("deplacement_kg", MASSE), "ballast": ("lest_kg", MASSE),
          "air_draft": ("tirant_air_m", LONG), "total_sail_area": ("voilure_m2", AIRE),
          "mainsail_area": ("gv_m2", AIRE), "jib_area": ("genoese_m2", AIRE)}


def infobox(t):
    i = re.search(r"\{\{\s*Infobox sailboat specifications", t, re.I)
    if not i:
        return {}
    t = re.sub(r"<!--.*?-->", "", t[i.start():], flags=re.S)
    t = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    prof, liens, j, parts, cur = 0, 0, 0, [], ""
    while j < len(t):
        deux = t[j:j + 2]
        if deux in ("{{", "}}", "[[", "]]"):
            if deux == "{{": prof += 1
            elif deux == "}}": prof -= 1
            elif deux == "[[": liens += 1
            else: liens -= 1
            cur += deux; j += 2
            if prof == 0:
                parts.append(cur[:-2]); break
            continue
        if t[j] == "|" and prof == 1 and liens == 0:
            parts.append(cur); cur = ""
        else:
            cur += t[j]
        j += 1
    out = {}
    for p in parts[1:]:
        if "=" in p:
            k, v = p.split("=", 1)
            if v.strip():
                out[k.strip().lower()] = v.strip()
    return out


def quantites(v, unites):
    """Toutes les valeurs métriques d'un champ, dans l'ordre. Une plage ou une unité inconnue est ignorée."""
    out = []
    def conv(m):
        a = [x.strip() for x in m.group(1).split("|")]
        if len(a) >= 2 and a[1] in unites:
            try: out.append(float(a[0].replace(",", "")) * unites[a[1]])
            except ValueError: pass
        elif len(a) >= 4 and a[1] == "ft" and a[3] == "in" and unites is LONG:
            try: out.append(float(a[0]) * .3048 + float(a[2]) * .0254)
            except ValueError: pass
        return " "
    reste = re.sub(r"\{\{\s*(?:convert|cvt)\s*\|([^{}]*)\}\}", conv, v, flags=re.I)
    if not out:
        u = "|".join(sorted(map(re.escape, unites), key=len, reverse=True))
        m = re.match(rf"\s*([\d][\d,]*(?:\.\d+)?)\s*(?:&nbsp;)?\s*({u})(?![A-Za-z0-9²])", reste.replace("&nbsp;", " "))
        if m:
            out.append(float(m.group(1).replace(",", "")) * unites[m.group(2)])
    return out


def noms(v):
    """Texte lisible d'un champ « constructeur / architecte » : liste de noms."""
    v = re.sub(r"\{\{\s*(?:plainlist|unbulleted list|ubl|flatlist|hlist)\s*\|", " ; ", v, flags=re.I)
    v = re.sub(r"\{\{\s*(?:flag|flagicon|flagcountry)[^{}]*\}\}", "", v, flags=re.I)
    v = re.sub(r"\[\[(?:File|Image):[^\]]*\]\]", "", v, flags=re.I)
    v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v)
    v = re.sub(r"<br\s*/?>|\n\s*\*|\*", " ; ", v, flags=re.I)
    v = re.sub(r"\{\{[^{}]*\}\}", " ", v)
    v = re.sub(r"<[^>]+>|\{\{|\}\}|''+|\|", " ", v)
    out = []
    for x in html.unescape(v).split(";"):
        x = re.sub(r"\([^()]*\)?", "", x)
        x = re.sub(r"\s+", " ", x).strip(" ,.:-&")
        if len(x) > 1 and x not in out and not re.fullmatch(r"(?i)(and|various|others?|unknown|many|home ?built|amateur)( builders)?", x) and not x.endswith(":"):
            out.append(x)
    return out


def slugifier(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def cle(s):
    k = slugifier(re.sub(r"\([^)]*\)", "", s)).replace("-", "")
    return re.sub(r"^(jeanneau|beneteau|dufour|bavaria|hanse|elan)(?=(sun|first|oceanis|grandlarge|cruiser|\d))", "", k)


# mêmes bateaux sous leur nom d’export (cotes comparées le 30/11/2026) : déjà fichés
MEMES = {"Beneteau 31", "Beneteau 34", "Beneteau 34.7", "Beneteau 37"}


def fiche(page):
    ib = infobox(page["texte"])
    titre = page["titre"]
    nom = re.sub(r"\s*\((?:sailboat|keelboat|dinghy|yacht|boat|catamaran|trimaran|sailing)[^)]*\)\s*$", "", titre, flags=re.I)
    nom = re.sub(r"^Beneteau\b", "Bénéteau", nom)
    constructeurs = ["Bénéteau" if c == "Beneteau" else c for c in noms(ib.get("builder", "")) if ")" not in c]
    # Décision prise (01/12/2026) : un monotype ou une classe sans chantier unique (infobox sans `builder`) part
    # comme classe (`monotype`), avec le seuil de 5 cotes sourcées intact ; le constructeur reste vide, jamais inventé.
    monotype = not constructeurs and not ib.get("builder", "").strip()
    if not constructeurs and not monotype:
        return None, "constructeur illisible"
    if constructeurs and len(constructeurs[0]) > 60:
        return None, "constructeur illisible"
    url = "https://en.wikipedia.org/w/index.php?title=" + urllib.parse.quote(titre.replace(" ", "_")) + f"&oldid={page['revid']}"
    val, cit, div = {}, {}, []
    for p, (champ, unites) in CHAMPS.items():
        if p not in ib:
            continue
        q = [x for x in quantites(ib[p], unites) if x > 0]
        if not q:
            continue
        cit[champ] = f"| {p} = " + re.sub(r"\s+", " ", ib[p])[:220]
        val[champ] = q if champ == "draft" else q[0]
    loa = val.get("loa_m")
    if not loa or not 1.5 <= loa <= 45:
        return None, "longueur absente ou hors bornes"
    coques = (ib.get("hulls", "") + " " + ib.get("type", "")).lower()
    genre = "trimaran" if "trimaran" in coques else "catamaran" if ("catamaran" in coques or "proa" in coques) else \
            "monocoque" if "monohull" in coques else ""

    coherence(val, cit, div, loa, genre)
    if len(val) < 5:
        return None, "moins de 5 cotes"
    b = {"slug": slugifier(nom), "nom": nom, "constructeur": constructeurs[0] if constructeurs else "",
         "origine": "wikipedia-en", "genre": genre}
    return completer(b, val, cit, div, ib, url, monotype, constructeurs)


def coherence(val, cit, div, loa, genre):
    """Écarte (et signale) une cote hors des proportions du bateau. Partagé avec fiches_bateaux_autres.py."""
    def ecarter(champ, pourquoi):
        v = val.pop(champ)
        v = " / ".join(f"{x:.2f}" for x in v) if isinstance(v, list) else f"{v:.2f}"
        div.append(f"Valeur écartée ({champ} = {v}) : {pourquoi}. Ligne de la source : « {cit.pop(champ)} ».")
    for c in ("hull_length_m", "lwl_m"):
        if c in val and not .4 * loa <= val[c] <= loa * 1.005:
            ecarter(c, f"incohérente avec la longueur hors-tout de {loa:.2f} m")
    if "beam_m" in val and not .07 * loa <= val["beam_m"] <= (1.1 if genre in ("catamaran", "trimaran") else .75) * loa:
        ecarter("beam_m", f"incohérente avec la longueur hors-tout de {loa:.2f} m")
    if "draft" in val and not all(.03 <= x <= min(.6 * loa, 6) for x in val["draft"]):
        ecarter("draft", "tirant d’eau hors des proportions du bateau")
    if "deplacement_kg" in val and not .5 <= val["deplacement_kg"] / loa ** 3 <= 45:
        ecarter("deplacement_kg", "déplacement hors des proportions du bateau")
    if "lest_kg" in val and "deplacement_kg" in val and val["lest_kg"] >= .75 * val["deplacement_kg"]:
        ecarter("lest_kg", "lest trop proche ou au-dessus du déplacement")
    if "tirant_air_m" in val and not .6 * loa <= val["tirant_air_m"] <= 2.5 * loa:
        ecarter("tirant_air_m", "tirant d’air hors des proportions du bateau")
    for c in ("voilure_m2", "voilure_pres_m2", "gv_m2", "genoese_m2"):
        if c in val and not .05 <= val[c] / loa ** 2 <= 3.5:
            ecarter(c, "surface hors des proportions du bateau")
    if "gv_m2" in val and "voilure_m2" in val and val["gv_m2"] > val["voilure_m2"] * 1.01:
        ecarter("gv_m2", "grand-voile plus grande que la voilure totale")


def completer(b, val, cit, div, ib, url, monotype, constructeurs):
    if monotype:
        b["monotype"] = True
    if len(constructeurs) > 1:
        b["autres_constructeurs"] = [c for c in constructeurs[1:6] if len(c) <= 60]
    arch = noms(ib.get("designer", "") or ib.get("architect", ""))[:3]
    if arch and len(", ".join(arch)) <= 90:
        b["architecte"] = ", ".join(arch).replace(" and ", " et ")
    sources = []
    def src(champ, citation):
        sources.append({"url": url, "champ": champ, "citation": citation, "consulte_le": DATE})
    for champ, v in val.items():
        if champ == "draft":
            lo, hi = min(v), max(v)
            t = ib["draft"].lower()
            if hi - lo > .01:
                b["draft_min_m"], b["draft_max_m"] = round(lo, 2), round(hi, 2)
                src("draft_min_m", cit[champ]); src("draft_max_m", cit[champ])
            else:
                bas = re.search(r"\b(down|extended|lowered)\b", t)
                haut = re.search(r"\b(up|retracted|raised)\b", t)
                k = "draft_max_m" if bas and not haut else "draft_min_m"
                b[k] = round(lo, 2)
                b["tirant_position"] = "dérive ou quille basse" if bas and not haut else "dérive ou quille haute" if haut and not bas else ""
                src(k, cit[champ])
        else:
            b[champ] = round(v) if champ.endswith("_kg") else round(v, 2)
            src(champ, cit[champ])
    an = re.search(r"\b(1[89]\d\d|20[0-2]\d)\b", ib.get("year", ""))
    if an:
        b["production_debut"] = int(an.group(1))
        src("production_debut", "| year = " + an.group(1))
    if "builder" in ib:
        src("constructeur", "| builder = " + re.sub(r"\s+", " ", ib["builder"])[:220])
    b.update(sources=sources, divergences=div, confiance="moyenne", releve_le=DATE)
    return b, ""


def main():
    d = json.loads(SOURCE.read_text(encoding="utf-8"))
    anciennes = {b["slug"]: b for b in d["bateaux"] if b.get("origine") == "wikipedia-en"}
    base = [b for b in d["bateaux"] if b.get("origine") != "wikipedia-en"]
    slugs = {b["slug"] for b in base}
    cles = {cle(b["nom"]) for b in base}
    # variantes d'écriture des modèles déjà fichés (Beneteau Oceanis / Bénéteau Océanis…)
    cles |= {cle(b["slug"]) for b in base}
    raisons, neuf = Counter(), []
    for page in sorted(json.loads(CACHE.read_text(encoding="utf-8")), key=lambda p: p["titre"]):
        b, r = fiche(page)
        if not b:
            raisons[r] += 1
            continue
        if page["titre"] in MEMES or cle(b["nom"]) in cles or not b["slug"] or b["slug"] == "index":
            raisons["déjà fiché"] += 1
            continue
        if b["slug"] in slugs:
            b["slug"] = slugifier(page["titre"])
            if b["slug"] in slugs:
                raisons["doublon"] += 1
                continue
        slugs.add(b["slug"]); cles.add(cle(b["nom"]))
        if b["slug"] in anciennes and anciennes[b["slug"]].get("images"):
            b["images"] = anciennes[b["slug"]]["images"]
        neuf.append(b)
    print("nouvelles fiches :", len(neuf), "| refusées :", dict(raisons))
    print("avec écart signalé :", sum(1 for b in neuf if b["divergences"]))
    print("constructeurs :", Counter(b["constructeur"] for b in neuf).most_common(40))
    if "--ecrire" in sys.argv:
        d["bateaux"] = base + neuf
        d["objet"] = "Cotes techniques des voiliers fichés sur sailingmore.fr"
        SOURCE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("écrit")
    else:
        import random
        for b in random.Random(3).sample(neuf, min(3, len(neuf))):
            print(json.dumps(b, ensure_ascii=False))
        print([b["nom"] for b in neuf if b["constructeur"].lower().startswith(("bene", "béné", "jeanneau", "dufour"))][:60])


if __name__ == "__main__":
    main()
