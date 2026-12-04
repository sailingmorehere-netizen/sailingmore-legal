#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Importeur : ajoute à site/bateaux-fiches.json les voiliers à infobox de huit autres Wikipédia (sv, nl, de, da, it, es ; ru, pl comme sources).

N'écrit aucun HTML (seul fiches_bateaux.py le fait). Ajoute seulement : une fiche existante n'est jamais touchée.
Rejouable : les fiches `origine = wikipedia-autre` sont reconstruites depuis cache/bx-autres/, images conservées.
Relève (GET seuls) : cache/_f56a_releve.py (pages) et cache/_f56a_liens.py (article anglais, élément Wikidata) ; ru et pl : cache/t28/releve.py.
Seuil : nom + constructeur + 5 cotes physiques distinctes. Décision de la tâche 67 appliquée aux gabarits de
classe (nl, de, da, it, es) : sans chantier nommé, la fiche part comme monotype, constructeur vide. En suédois le
gabarit décrit des modèles de série : sans `tillverkare`, la page est refusée.
    python3 scripts/fiches_bateaux_autres.py [--ecrire]
"""
import json, re, sys, urllib.parse
from collections import Counter

from fiches_bateaux_import import RACINE, SOURCE, cle, coherence, noms, slugifier

CACHE = RACINE / "cache/bx-autres"
DATE = "2026-12-03"
ORIGINE = "wikipedia-autre"
TARDIVES = {"ru": "2026-12-04", "pl": "2026-12-04"}   # relevées après coup : elles ne prennent jamais la place d'une fiche
CYRILLIQUE = {"м²": "m²", "кв. м": "m²", "м2": "m²", "кг": "kg", "см": "cm", "мм": "mm", "м": "m"}
GABARIT = {"sv": "Segelbåtsfakta", "nl": "Infobox zeilboot", "de": "Infobox Bootsklasse", "da": "Infoboks sejlbåd",
           "it": "Barca a vela", "es": "Ficha de embarcación a vela",
           "ru": "Карточка класса яхт", "pl": "Jacht infobox"}
# paramètre -> champ ; « tirant » accepte une plage (dérive haute / basse)
CHAMPS = {
    "sv": {"längd": "loa_m", "vattenlinjeslängd": "lwl_m", "vattenlinjelängd": "lwl_m", "bredd": "beam_m", "djup": "tirant",
           "deplacement": "deplacement_kg", "kölvikt": "lest_kg"},
    "nl": {"lengte": "loa_m", "lengte_waterlijn": "lwl_m", "waterlijnlengte": "lwl_m", "breedte": "beam_m", "diepgang": "tirant",
           "massa": "deplacement_kg", "ballastgewicht": "lest_kg", "zeiloppervlakte": "voilure_m2", "zeiloppervlak": "voilure_m2",
           "grootzeil": "gv_m2", "fok": "genoese_m2", "genua": "genoese_m2", "spinnaker": "spi_m2"},
    "de": {"Länge üA": "loa_m", "Länge WL": "lwl_m", "Breite üA": "beam_m", "Tiefgang": "tirant",
           "Gewicht (segelfertig)": "deplacement_kg", "Gewicht (Ballast, Kiel)": "lest_kg",
           "Segelfläche am Wind": "voilure_pres_m2", "Großsegel": "gv_m2", "Fock": "genoese_m2", "Genua": "genoese_m2",
           "Spinnaker": "spi_m2"},
    "da": {"loa": "loa_m", "loh": "hull_length_m", "lwl": "lwl_m", "bredde": "beam_m", "Bredde": "beam_m", "dybgang": "tirant",
           "skrogvægt": "poids_coque_kg", "kølvægt": "lest_kg", "sejlareal": "voilure_m2", "storsejl": "gv_m2", "fok": "genoese_m2",
           "spiler": "spi_m2"},
    "it": {"lunghezza_fuori_tutto": "loa_m", "lunghezza_galleggiamento": "lwl_m", "larghezza": "beam_m",
           "immersione_scafo": "tirant", "immersione_deriva": "tirant", "peso": "deplacement_kg",
           "superficie velica": "voilure_m2", "superficie": "voilure_m2", "superficie_randa": "gv_m2",
           "superficie_fiocco": "genoese_m2", "superficie_genoa": "genoese_m2", "superficie_spinnaker": "spi_m2"},
    "es": {"eslora": "loa_m", "LLF": "lwl_m", "manga": "beam_m", "calado": "tirant", "desplazamiento": "deplacement_kg",
           "peso": "deplacement_kg", "lastre": "lest_kg", "mayor": "gv_m2", "foque": "genoese_m2", "génova": "genoese_m2",
           "spinnaker": "spi_m2"},
    "ru": {"наибольшая длина": "loa_m", "длина корпуса": "hull_length_m", "длина по ватерлинии": "lwl_m", "ширина габаритная": "beam_m",
           "бимс": "beam_m", "ширина корпуса": "beam_m", "осадка": "tirant", "водоизмещение": "deplacement_kg", "масса корпуса": "poids_coque_kg",
           "площадь парусов": "voilure_m2", "площадь грота": "gv_m2", "площадь фока": "genoese_m2", "площадь стакселя": "genoese_m2",
           "площадь спинакера": "spi_m2"},
    # unités fixées par le gabarit polonais : m, m², kg ; zanurzenie (zmin, zmax) en cm
    "pl": {"długość": "loa_m", "lwk": "lwl_m", "szerokość": "beam_m", "zmin": "tirant", "zmax": "tirant", "wyporność": "deplacement_kg",
           "masa": "deplacement_kg", "balast": "lest_kg", "powierzchnia": "voilure_m2", "grot": "gv_m2", "fok": "genoese_m2",
           "spinaker": "spi_m2"},
}
# gabarits à unité fixe (la valeur nue est en m, kg, m²) ; ailleurs l'unité doit être écrite
UNITE_FIXE = {"nl", "de", "it", "pl"}
# en italien « costruttori » porte souvent l'architecte : seul « cantiere » (chantier) est lu
CONSTRUCTEUR = {"sv": ("tillverkare",), "it": ("cantiere",)}
PAS_UN_BATEAU = {"America's Cup World Series 2011-2013"}
# un bateau unique, ou un modèle déjà fiché sous un autre nom (cotes comparées le 03/12/2026)
ECARTEES = {"S/Y Moshulu", "Jeanneau Gin Fizz", "Scampi", "Hallberg-Rassy 24", "Efsix",
            "Moth international", "I Love Poland",
            "Venus"}   # Moth et Venus (= Venus 22, cotes identiques) déjà fichés ; I Love Poland : une unité, pas un modèle
ARCHITECTE = {"sv": ("konstruktör",), "nl": ("architect",), "da": ("designer",), "it": ("Progettista",)}
ANNEE = {"pl": ("rok",), "ru": ("год",), "sv": ("tillverkningsår",), "nl": ("jaar",), "da": ("år", "year"), "it": ("varata",)}
BORNE = {"max": "≤", "maximal": "≤", "maximaal": "≤", "máx": "≤", "min": "≥", "mind": "≥", "minimum": "≥", "mín": "≥", "minimaal": "≥"}


# modèles de chantier dont l'encadré ne nomme pas le chantier mais dont le texte de l'article le fait :
# (langue, titre) -> (chantier, passage exact de l'article, cité tel quel ; s'il disparaît, le script s'arrête)
CHANTIER_TEXTE = {
    ("nl", "Marieholm 26"): ("Marieholms Bruk", r"gebouwd door de voormalige scheepswerf \[\[Marieholms Bruk\]\]"),
    ("de", "LM 27"): ("LM Yachting", r"in einer \[\[Dänemark\|dänischen\]\] \[\[Werft\]\], LM Yachting"),
    ("de", "Dehler 60"): ("Dehler", r"jemals von \[\[Dehler Yachtbau\|Dehler\]\] hergestellt wurde"),
    ("de", "Maxi 68"): ("Erje Produkter", r"auf der \[\[Werft\]\] Erje Produkter, Mariestad gebaut"),
    ("de", "Bavaria Cruiser 41 (2013)"): ("Bavaria Yachtbau", r"des deutschen Herstellers \[\[Bavaria Yachtbau\]\]"),
    ("de", "Dufour 455 Grand Large"): ("Dufour Yachts", r"des \[\[Frankreich\|französischen\]\] Herstellers \[\[Dufour Yachts\]\]"),
    ("de", "Dufour Classic 43"): ("Dufour Yachts", r"aus der Werft \[\[Dufour Yachts\]\]"),
    ("de", "Hanse 315"): ("HanseYachts", r"der deutschen Werft \[\[HanseYachts\]\]"),
    ("it", "RS Feva"): ("RS Sailing", r"Viene prodotta dal cantiere inglese RS Sailing"),
}


def infobox(t, lg):
    i = re.search(r"\{\{\s*" + GABARIT[lg], t, re.I)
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
                out[k.strip()] = v.strip()
    return out


def nombre(s, unite):
    """« 5,25 », « 1.700 » (kg, mm), « 1 700 » -> float ; écriture ambiguë -> None."""
    s = s.replace(" ", "")
    if unite in ("kg", "mm"):
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
            return float(s.replace(".", ""))
        if re.fullmatch(r"\d+([.,]\d{1,2})?", s):
            return float(s.replace(",", "."))
        return None
    return float(s.replace(",", ".")) if re.fullmatch(r"\d+([.,]\d{1,3})?", s) else None


def mesure(v, champ, lg):
    """(valeurs en unités métriques, borne) ou None : seule une écriture sans équivoque est lue."""
    t = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v).replace("&nbsp;", " ").replace("\xa0", " ").replace("''", "")
    t = re.sub(r"\{\{\s*(?:nowrap|formatnum:?)\s*\|?([^{}|]*)\}\}", r"\1", t, flags=re.I)
    t = re.sub(r"\s+", " ", t).strip().rstrip(".")
    if lg == "ru":
        for cyr, lat in CYRILLIQUE.items():
            t = t.replace(cyr, lat)
        t = t.rstrip(".")
    if lg == "pl" and champ == "tirant" and re.fullmatch(r"\d+(?:[.,]\d+)?", t):
        t += " cm"
    borne = ""
    m = re.match(r"(?i)(maximal|maximaal|minimaal|minimum|máx|mín|max|mind|min)\b\.?\s*:?\s*", t)
    if m:
        borne = BORNE[m.group(1).lower()]
        t = t[m.end():]
    genre = "kg" if champ.endswith("_kg") else "m2" if champ.endswith("_m2") else "m"
    unites = {"kg": {"kg": 1.0}, "m2": {"m²": 1.0, "m2": 1.0, "kvm": 1.0}, "m": {"m": 1.0, "cm": .01, "mm": .001, "meter": 1.0}}[genre]
    u = "|".join(sorted(map(re.escape, unites), key=len, reverse=True))
    n = r"(\d{1,3}(?: \d{3})+|\d+(?:[.,]\d+)?)"
    sep = r"\s*(?:-|–|—|/)\s*"
    r = re.fullmatch(rf"{n}(?:\s*({u}))?(?:{sep}{n}(?:\s*({u}))?)?", t)
    if not r:
        return None
    a, ua, b, ub = r.groups()
    unite = ub or ua
    if (ua and ub and ua != ub) or (not unite and lg not in UNITE_FIXE) or (b and champ != "tirant"):
        return None
    vals = [nombre(x, unite or genre) for x in (a, b) if x]
    if any(x is None or x <= 0 for x in vals):
        return None
    return [x * unites.get(unite, 1.0) for x in vals], borne


def fiche(page, lg):
    ib = infobox(page["texte"], lg)
    nom = re.sub(r"\s*\([^()]*\)\s*$", "", page["titre"]).strip()
    url = f"https://{lg}.wikipedia.org/w/index.php?title=" + urllib.parse.quote(page["titre"].replace(" ", "_")) + f"&oldid={page['revid']}"
    brut = next((ib[p] for p in CONSTRUCTEUR.get(lg, ()) if p in ib), "")
    pcons = next((p for p in CONSTRUCTEUR.get(lg, ()) if p in ib), "")
    # suédois : « Wilenius båtvarv, Borgå, Finland » -> le nom avant la virgule, sans le lieu
    constructeurs = [c for c in noms(re.sub(r",[^<\n*\[]*$", "", brut) if lg == "sv" else brut) if len(c) <= 60 and ")" not in c and not re.search(r"(?i)former|diverse|olika|vari$|amatör", c)]
    passage = ""
    if not constructeurs and (lg, page["titre"]) in CHANTIER_TEXTE:
        chantier, motif = CHANTIER_TEXTE[lg, page["titre"]]
        r = re.search(motif, page["texte"])
        if not r:
            raise SystemExit(f"{page['titre']} : passage nommant le chantier introuvable")
        constructeurs, passage, brut = [chantier], r.group(0), ""
    monotype = not constructeurs
    if monotype and (lg == "sv" or brut.strip()):
        return None, "constructeur absent ou illisible"
    val, cit, bornes, tirants = {}, {}, {}, []
    for p, champ in CHAMPS[lg].items():
        if p not in ib:
            continue
        r = mesure(ib[p], champ, lg)
        if lg == "pl" and champ == "tirant" and r and not all(.03 <= x <= 6 for x in r[0]):
            r = None
        if not r:
            continue
        ligne = f"| {p} = " + re.sub(r"\s+", " ", ib[p])[:200]
        if champ == "tirant":
            tirants += [(x, ligne, r[1]) for x in r[0]]
        elif champ not in val:
            val[champ], cit[champ] = r[0][0], ligne
            if r[1]:
                bornes[champ] = r[1]
    if lg == "sv":      # les voiles suédoises sont nommées : segelN = nom, segelNyta = surface
        for i in range(1, 6):
            quoi, aire = ib.get(f"segel{i}", "").lower(), ib.get(f"segel{i}yta", "")
            champ = "gv_m2" if "storsegel" in quoi else "genoese_m2" if re.search(r"genua|fock|kryssfock", quoi) \
                else "spi_m2" if "spinnaker" in quoi else None
            r = mesure(aire, champ, lg) if champ and aire else None
            if r and champ not in val:
                val[champ] = r[0][0]
                cit[champ] = f"| segel{i} = " + re.sub(r"\s+", " ", ib[f"segel{i}"])[:80] + f" | segel{i}yta = " + re.sub(r"\s+", " ", aire)[:60]
    if tirants:
        val["draft"] = [x for x, _, _ in tirants]
        cit["draft"] = " ".join(dict.fromkeys(c for _, c, _ in tirants))[:220]
    loa = val.get("loa_m") or val.get("hull_length_m")
    if not loa or not 1.5 <= loa <= 45:
        return None, "longueur absente ou hors bornes"
    tete = page["texte"][:2500].lower()
    genre = "trimaran" if "trimaran" in tete else "catamaran" if re.search(r"[ck]atamar[aá]n", tete) else ""
    div = []
    coherence(val, cit, div, loa, genre)
    if "voilure_m2" in val and "gv_m2" in val and val["voilure_m2"] > 5 * val["gv_m2"]:
        v = val.pop("voilure_m2")
        div.append(f"Valeur écartée (voilure_m2 = {v:.2f}) : surface hors des proportions du bateau. "
                   f"Ligne de la source : « {cit.pop('voilure_m2')} ».")
    if "lwl_m" in val and val["lwl_m"] > loa * 1.005:
        val.pop("lwl_m")
    if len(val) < 5:
        return None, "moins de 5 cotes"
    b = {"slug": slugifier(nom), "nom": nom, "constructeur": constructeurs[0] if constructeurs else "", "origine": ORIGINE, "genre": genre}
    if monotype:
        b["monotype"] = True
    if len(constructeurs) > 1:
        b["autres_constructeurs"] = constructeurs[1:6]
    sources = []

    def src(champ, citation):
        sources.append({"url": url, "champ": champ, "citation": citation, "consulte_le": TARDIVES.get(lg, DATE)})
    for champ, v in val.items():
        if champ == "draft":
            lo, hi = min(v), max(v)
            if hi - lo > .01:
                b["draft_min_m"], b["draft_max_m"] = round(lo, 2), round(hi, 2)
                src("draft_min_m", cit[champ]); src("draft_max_m", cit[champ])
            else:
                b["draft_min_m"] = round(lo, 2)
                src("draft_min_m", cit[champ])
                if tirants[0][2]:
                    bornes["draft_min_m"] = tirants[0][2]
        else:
            b[champ] = round(v) if champ.endswith("_kg") else round(v, 2)
            src(champ, cit[champ])
    bornes = {k: v for k, v in bornes.items() if k in b}
    if bornes:
        b["bornes"] = bornes
    p = next((p for p in ARCHITECTE.get(lg, ()) if p in ib), None)
    if p:
        a = ", ".join(noms(ib[p])[:3])
        if a and len(a) <= 90:
            b["architecte"] = re.sub(r" (and|och|en|og|e) ", " et ", a)
            src("architecte", f"| {p} = " + re.sub(r"\s+", " ", ib[p])[:200])
    p = next((p for p in ANNEE.get(lg, ()) if p in ib), None)
    an = re.search(r"\b(1[89]\d\d|20[0-2]\d)\b", ib[p]) if p else None
    if an:
        b["production_debut"] = int(an.group(1))
        src("production_debut", f"| {p} = " + re.sub(r"\s+", " ", ib[p])[:200])
    if constructeurs:
        src("constructeur", passage or f"| {pcons} = " + re.sub(r"\s+", " ", brut)[:200])
    b.update(sources=sources, divergences=div, confiance="moyenne", releve_le=TARDIVES.get(lg, DATE))
    return b, ""


def noyau(nom):
    """Nom réduit pour reconnaître un modèle déjà fiché sous un autre mot (jolle, klasse, class…)."""
    k = re.sub(r"\([^)]*\)", "", nom)
    k = re.sub(r"(?i)[ -]?(jolle[n]?|klass(e|en)?|class(e)?|jol|boot|dinghy)\b|(?<=\w)(jolle|klasse|jol)\b", "", k)
    return cle(k) or cle(nom)


def main():
    d = json.loads(SOURCE.read_text(encoding="utf-8"))
    anciennes = {b["slug"]: b for b in d["bateaux"] if b.get("origine") == ORIGINE}
    base = [b for b in d["bateaux"] if b.get("origine") != ORIGINE]
    slugs = {b["slug"] for b in base}
    cles = {f(b[k]) for b in base for f in (cle, noyau) for k in ("nom", "slug")}
    urls_en = {urllib.parse.unquote(s["url"].split("title=")[1].split("&")[0]).replace("_", " ")
               for b in base for s in b["sources"] if s.get("url", "").startswith("https://en.wikipedia.org/w/index.php?title=")}
    liens = json.loads((CACHE / "liens.json").read_text(encoding="utf-8"))
    candidats, raisons = [], Counter()
    for lg in GABARIT:
        for page in sorted(json.loads((CACHE / f"{lg}.json").read_text(encoding="utf-8")), key=lambda p: p["titre"]):
            if page["titre"] in PAS_UN_BATEAU:
                continue
            b, r = fiche(page, lg)
            if not b:
                raisons[f"{lg} : {r}"] += 1
                continue
            candidats.append((b, lg, page["titre"], liens.get(f"{lg}:{page['titre']}", {})))
    # le même bateau sur plusieurs Wikipédia (même élément Wikidata) : on garde la page la mieux cotée
    candidats.sort(key=lambda c: (c[1] in TARDIVES, -len(c[0]["sources"])))
    neuf, qids = [], set()
    for b, lg, titre, li in candidats:
        en = li.get("en", "")
        if lg in TARDIVES:      # nom en caractères latins : celui de l'article anglais s'il existe, jamais une translittération
            latin = re.sub(r"\s*\([^()]*\)\s*$", "", en or b["nom"]).strip()
            if re.search(r"[\u0400-\u04ff]", latin):
                raisons[f"{lg} : pas de nom en caractères latins"] += 1
                continue
            b["nom"], b["slug"] = latin, slugifier(latin.replace("ł", "l").replace("Ł", "L"))
        k = {cle(b["nom"]), noyau(b["nom"])} | ({cle(en), noyau(en)} if en else set())
        b["constructeur"] = "Bénéteau" if b["constructeur"] == "Beneteau" else b["constructeur"]
        if b["nom"] in ECARTEES or en in urls_en or k & cles or (li.get("qid") and li["qid"] in qids) or not b["slug"] or b["slug"] == "index":
            raisons["déjà fiché"] += 1
            continue
        if b["slug"] in slugs:
            b["slug"] += "-" + lg
        slugs.add(b["slug"]); cles |= k; qids.add(li.get("qid"))
        if b["slug"] in anciennes and anciennes[b["slug"]].get("images"):
            b["images"] = anciennes[b["slug"]]["images"]
        neuf.append(b)
    neuf.sort(key=lambda b: b["slug"])
    print("nouvelles fiches :", len(neuf), "| refusées :", dict(raisons))
    print("par langue :", Counter(b["sources"][0]["url"][8:10] for b in neuf), "| avec écart :", sum(1 for b in neuf if b["divergences"]))
    print("constructeurs :", Counter(b["constructeur"] for b in neuf).most_common(30))
    if "--ecrire" in sys.argv:
        d["bateaux"] = base + neuf
        SOURCE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("écrit")
    else:
        for b in neuf:
            print(f"{b['nom']} | {b['constructeur']} | " + " ".join(f"{k.rsplit('_', 1)[0]}={b[k]}" for k in
                  ("loa_m", "hull_length_m", "beam_m", "draft_min_m", "draft_max_m", "deplacement_kg", "lest_kg", "gv_m2", "voilure_m2", "voilure_pres_m2") if k in b))


if __name__ == "__main__":
    main()
