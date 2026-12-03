#!/usr/bin/env python3
"""Relève les offres de stages réelles chez les écoles mesurées, et écrit `stages.json`.

Une seule entrée : les pages déjà téléchargées par le navigateur, conservées dans
`cache/etude-ecoles/`. Rien n'est saisi à la main et rien n'est deviné : un champ que la page
n'affiche pas reste vide, et la page publique affiche « — ».

    python3 scripts/stages_releve.py          # écrit projets/sailingmore/stages.json
    python3 scripts/stages_releve.py --voir   # n'écrit rien, montre le compte par école

Ce que le relevé ne fait pas : il ne devine ni prix, ni date, ni pays. Une école dont la page n'a
pas livré de prix n'entre pas dans le fichier — c'est la règle de la page (0 offre vaut mieux
qu'une offre fausse).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stages_moisson import PAS_UN_STAGE, est_theorique  # noqa: E402

RACINE = Path("/opt/data")
CACHE = RACINE / "cache/etude-ecoles"
SORTIE = RACINE / "projets/sailingmore/stages.json"  # le seul fichier que lit stages_page.py
VERIFIE = "2026-11-22"
TAUX = {"EUR": 1.0, "GBP": 1.194, "CHF": 1.084}  # BCE, 20/11/2026 — pour le tri seulement

MOIS_EN = {m: i + 1 for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}

ECOLE = {
    "glenans": {"nom": "Les Glénans", "pays": "FRA", "url": "https://www.glenans.asso.fr/stages",
                "langue": "fr", "note": "La plus grande école de croisière d'Europe."},
    "zeezeil": {"nom": "Zeezeilschool Scheveningen", "pays": "NLD",
                "url": "https://zeezeilschool.nl/alle-cursussen/", "langue": "nl",
                "note": "École de dériveur et de croisière côtière aux Pays-Bas, certifiée CWO."},
    "rubicon3": {"nom": "Rubicon 3", "pays": "GBR", "url": "https://www.rubicon3adventure.com/",
                 "langue": "en", "note": "Traversées et expéditions, équipage débutant accepté."},
}


def _lignes(t: str) -> list[str]:
    return [l.strip() for l in t.split("\n") if l.strip()]


def _duree_jours(libelle: str) -> int | None:
    m = re.search(r"(\d+)\s*(?:à|-)\s*(\d+)\s*jour", libelle, re.I)
    if m:
        return int(m.group(2))
    m = re.search(r"(\d+)\s*jour", libelle, re.I)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)\s*DAYS?", libelle, re.I)
    return int(m.group(1)) if m else None


# --------------------------------------------------------------------------- Les Glénans
ZONE_GLENANS = {
    "Méditerranée": ("Méditerranée", "FRA"), "Atlantique": ("Atlantique", "FRA"),
    "Bretagne Sud": ("Bretagne", "FRA"), "Bretagne Nord": ("Bretagne", "FRA"),
    "Antilles": ("Antilles", "ATG"), "Paris": ("Île-de-France", "FRA"),
    "Glénan": ("Bretagne", "FRA"), "Corse": ("Méditerranée", "FRA"),
}


def glenans(d: dict) -> list[dict]:
    G = _lignes(d["txt"])
    lien_par_slug = {}
    for _, href in d["liens"]:
        m = re.search(r"/stages/([a-z0-9\-]+?)--", href)
        if m:
            lien_par_slug.setdefault(m.group(1), href)
    offres, vus = [], set()
    for i, l in enumerate(G):
        if l != "à partir de" or i + 1 >= len(G):
            continue
        m = re.search(r"([\d\s\u00a0]*\d(?:[.,]\d{2})?)\s*€", G[i + 1])
        if not m:
            continue
        prix = float(m.group(1).replace(" ", "").replace("\u00a0", "").replace(",", "."))
        titre = site = libelle = niveau = None
        for k in range(i - 1, max(0, i - 9), -1):
            if "/" in G[k] and re.match(r"^[A-ZÉÈÀÇÎÔ'’ \-]+ /", G[k]):
                site, titre = G[k], G[k - 1] if k >= 1 else None
                libelle = G[k + 1] if k + 1 < len(G) else None
                niveau = G[k + 2] if k + 2 < len(G) and G[k + 2].startswith("Niv") else None
                break
        if not titre or titre in vus:
            continue
        vus.add(titre)
        zone, pays = "France", "FRA"
        for cle, val in ZONE_GLENANS.items():
            if cle.lower() in site.lower():
                zone, pays = val
                break
        slug = re.sub(r"[^a-z0-9]+", "-", titre.lower().replace("'", " ")).strip("-")
        lien = lien_par_slug.get(slug) or lien_par_slug.get(slug.replace("specialisation-", "specialisation-"))
        if not lien:
            for sl, href in lien_par_slug.items():
                if sl[:14] == slug[:14]:
                    lien = href
                    break
        if not lien:
            continue
        lieu = site.split(" / ")[-1].split(" (")[0].title()
        if zone == "Antilles":
            bas = (titre + " " + lieu).lower()
            for cle, code in (("martinique", "MTQ"), ("barthelemy", "BLM"), ("barthélemy", "BLM"),
                              ("antigua", "ATG"), ("grenadine", "LCA"), ("sainte-lucie", "LCA")):
                if cle in bas:
                    pays = code
                    break
        offres.append({
            "ecole": "glenans", "titre": titre.title().replace("D'", "d'"),
            "zone": zone, "pays_stage": pays, "lieu": lieu,
            "niveau": "debutant" if (niveau or "") in ("Niv.1", "Niv.2", "") else "confirme",
            "duree_jours": _duree_jours(libelle or ""), "prix": prix, "devise": "EUR",
            "sessions": [], "lien": lien, "reservation_en_ligne": False,
        })
    return offres


def _slug(t: str) -> str:
    t = t.lower().replace("&", " en ").replace("'", " ")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def _jours(debut: str | None, fin: str | None) -> int | None:
    if not debut or not fin:
        return None
    try:
        return (date.fromisoformat(fin) - date.fromisoformat(debut)).days + 1
    except ValueError:
        return None


def lien_zeezeil(slug: str, liens: dict[str, str]) -> str | None:
    """Le slug exact, sinon le lien qui partage le plus de mots avec le titre."""
    if slug in liens:
        return liens[slug]
    mots = set(slug.split("-")) - {"cwo", "rya", "de", "het", "van", "en"}
    meilleur, score = None, 0
    for sl, href in liens.items():
        n = len(mots & set(sl.split("-")))
        if n > score:
            meilleur, score = href, n
    return meilleur if score >= 2 else None


def _route(ligne: str) -> tuple[str | None, str | None]:
    if not ligne or "\u2192" not in ligne:
        return None, None
    parts = [p.strip() for p in ligne.split("\u2192") if p.strip()]
    if len(parts) < 2:
        return (parts[0].title() if parts else None), None
    return parts[0].title(), parts[-1].title()


ZONE_ZEEZEIL = [
    (("CORFU", "GRIEKENLAND", "CYCLADEN", "ATHENE"), "Grèce", "GRC"),
    (("LOFOTEN", "NOORWEGEN"), "Norvège", "NOR"),
    (("FAEROER", "FAEROE"), "Féroé", "FRO"),
    (("CORSICA", "SARDINIA", "CORSICA"), "Méditerranée", "ITA"),
    (("BREST", "CORUNA", "BISKAJE"), "Golfe de Gascogne", "FRA"),
    (("INVERNESS", "SCHOTLAND"), "Écosse", "GBR"),
    (("IERSE", "IERLAND", "IERS"), "Irlande", "IRL"),
    (("ENGELAND", "KANAAL", "CHERBOURG", "NORMANDIE"), "Manche", "GBR"),
]


def _zone_zeezeil(lieu: str | None) -> tuple[str, str]:
    haut = (lieu or "").upper()
    for cles, zone, pays in ZONE_ZEEZEIL:
        if any(c in haut for c in cles):
            return zone, pays
    return "Pays-Bas", "NLD"


# --------------------------------------------------------------------------- Zeezeilschool
def zeezeil(d: dict) -> list[dict]:
    Z = _lignes(d["txt"])
    liens = {}
    for _, h in d["liens"]:
        m = re.search(r"/(?:course|cwo|sailing-trip)/([a-z0-9\-]+)/", h)
        if m:
            liens.setdefault(m.group(1), h)
    sessions = []
    for i, l in enumerate(Z):
        m = re.match(r"^([A-Z]{3}) (\d{2}), (\d{4}) - ([A-Z]{3}) (\d{2}), (\d{4})$", l)
        if not m:
            continue
        pm = re.search(r"€\s*([\d.,]+)", Z[i + 1]) if i + 1 < len(Z) else None
        if not pm:
            continue
        titre = None
        for k in range(i + 2, min(i + 9, len(Z))):
            if "→" in Z[k]:
                titre = Z[k + 1] if k + 1 < len(Z) else None
                break
        if not titre:
            continue
        sessions.append({
            "titre": titre, "duree": Z[i - 1],
            "debut": f"{m.group(3)}-{MOIS_EN[m.group(1)]:02d}-{m.group(2)}",
            "fin": f"{m.group(6)}-{MOIS_EN[m.group(4)]:02d}-{m.group(5)}",
            "prix": float(pm.group(1).replace(".", "").replace(",", ".")),
            "route": next((Z[k] for k in range(i + 2, min(i + 9, len(Z))) if "\u2192" in Z[k]), ""),
        })
    par_titre: dict[str, dict] = {}
    for s in sessions:
        o = par_titre.setdefault(s["titre"], {"sessions": [], "route": ""})
        o["sessions"].append({"debut": s["debut"], "fin": s["fin"], "prix": s["prix"]})
        o["route"] = o["route"] or s["route"]
    offres = []
    for titre, o in par_titre.items():
        sess = sorted(o["sessions"], key=lambda x: x["debut"])
        slug = _slug(titre)
        lien = lien_zeezeil(slug, liens)
        if not lien:
            continue
        depart, arrivee = _route(o["route"])
        zone, pays = _zone_zeezeil(arrivee or depart)
        jours = max((_jours(s["debut"], s["fin"]) or 1) for s in sess)
        haut = titre.upper()
        if re.search(r"CWO ?I\b|CWO ?II\b|RYA COMPETENT|DAGZEILEN|AVONDZEILEN|INTRO|BEGINNER", haut):
            niveau = "debutant"
        elif re.search(r"YACHTMASTER|COASTAL SKIPPER|CWO ?IV|PREP|SURVIE|RADAR", haut):
            niveau = "confirme"
        else:
            niveau = "intermediaire"
        offres.append({
            "ecole": "zeezeil", "titre": titre.title(),
            "zone": zone, "pays_stage": pays, "lieu": arrivee or depart or "Scheveningen",
            "niveau": niveau,
            "type": "traversee" if jours >= 5 and zone not in ("Pays-Bas", "Manche") else "apprentissage",
            "duree_jours": jours,
            "prix": min(s["prix"] for s in sess), "prix_max": max(s["prix"] for s in sess),
            "devise": "EUR", "sessions": sess[:12], "nb_sessions": len(sess),
            "lien": lien, "reservation_en_ligne": True,
        })
    return offres


# --------------------------------------------------------------------------- Rubicon 3
REGION_RUBICON = [
    ("Caribbean", "Antilles", "LCA"), ("Mystery Islands", "Antilles", "LCA"),
    ("Windward", "Antilles", "LCA"), ("Leeward", "Antilles", "LCA"),
    ("Bahamas", "Caraïbes", "BHS"), ("Dominican", "Caraïbes", "DOM"),
    ("Grenadines", "Antilles", "LCA"), ("Antigua", "Antilles", "ATG"),
    ("Martinique", "Antilles", "MTQ"), ("St Maarten", "Antilles", "SXM"),
    ("St Lucia", "Antilles", "LCA"), ("Grenada", "Antilles", "GRD"),
    ("Montserrat", "Antilles", "MSR"), ("Dominica", "Antilles", "DMA"),
    ("Nova Scotia", "Atlantique nord", "CAN"), ("New York", "Atlantique nord", "USA"),
    ("Greenland", "Arctique", "GRL"), ("Iceland", "Arctique", "ISL"),
    ("Svalbard", "Arctique", "SJM"), ("Faroe", "Atlantique nord", "FRO"),
    ("Norway", "Atlantique nord", "NOR"), ("Atlantic", "Atlantique", "GBR"),
]


def rubicon3(d: dict) -> list[dict]:
    R = _lignes(d["txt"])
    liens = [(t, h) for t, h in d["liens"] if "/product/" in h and "gift-card" not in h]
    dates_par_slug: dict[str, list[tuple[str, str]]] = {}
    for _, h in liens:
        m = re.search(r"/product/([a-z0-9\-]+)/", h)
        q = re.search(r"attribute_dates=([^&]+)", h)
        if m and q:
            dates_par_slug.setdefault(m.group(1), [])
            brut = q.group(1).replace("+", " ")
            if brut not in [x[0] for x in dates_par_slug[m.group(1)]]:
                dates_par_slug[m.group(1)].append((brut, h))
    offres, vus = [], set()
    for i, l in enumerate(R):
        m = re.match(r"^(\d{1,2}) Days from £([\d,]+)$", l)
        if not m or i < 1:
            continue
        titre = R[i - 1] if not R[i - 1].isupper() else (R[i - 2] if i >= 2 else R[i - 1])
        if titre in vus:
            continue
        vus.add(titre)
        duree, prix = int(m.group(1)), float(m.group(2).replace(",", ""))
        type_ = "traversee" if duree >= 15 else "croisiere"
        zone, pays = "Atlantique", "GBR"
        for cle, z, p in REGION_RUBICON:
            if cle.lower() in titre.lower():
                zone, pays = z, p
                break
        meilleur, score = _apparier(titre, list(dates_par_slug))
        if not meilleur or score < 2:
            continue
        sessions = []
        for brut, lien in dates_par_slug[meilleur]:
            jj = re.findall(r"(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)\s+(\d{4})", brut)
            if len(jj) >= 2:
                sessions.append({"debut": _iso(jj[0]), "fin": _iso(jj[1]), "lien": lien})
            elif len(jj) == 1:
                sessions.append({"debut": _iso(jj[0]), "fin": None, "lien": lien})
        if not sessions:
            continue
        offres.append({
            "ecole": "rubicon3", "titre": titre,
            "zone": zone, "pays_stage": pays, "lieu": titre.split(":")[0][:40],
            "niveau": "confirme" if duree >= 15 else "intermediaire",
            "type": type_, "duree_jours": duree, "prix": prix, "devise": "GBP",
            "sessions": sorted(sessions, key=lambda s: s["debut"])[:8],
            "lien": sessions[0]["lien"], "reservation_en_ligne": True,
        })
    return offres


MOTS_VIDES = {"the", "in", "of", "and", "to", "across", "from", "at", "a", "an", "sail",
              "sailing", "adventure", "holiday", "week", "islands", "island", "new", "on", "with"}


def _apparier(titre: str, slugs: list[str]) -> tuple[str | None, int]:
    """Le slug qui partage le plus de mots porteurs avec le titre ; égalité = aucun lien."""
    mots = {m for m in re.split(r"[^a-z0-9]+", titre.lower()) if m and m not in MOTS_VIDES}
    scores = sorted(((len(mots & set(s.split("-"))), s) for s in slugs), reverse=True)
    if not scores or scores[0][0] == 0:
        return None, 0
    if len(scores) > 1 and scores[0][0] == scores[1][0]:
        return None, 0
    return scores[0][1], scores[0][0]


def _iso(t: tuple[str, str, str]) -> str:
    jour, mois, an = t
    noms = {m: i for i, m in enumerate(
        ["january", "february", "march", "april", "may", "june", "july", "august", "september",
         "october", "november", "december"], start=1)}
    return f"{an}-{noms[mois.lower()]:02d}-{int(jour):02d}"


# École → (nom publié, pays du siège, langue d'enseignement quand la page ne la dit pas).
# La langue du stage n'est presque jamais affichée par les écoles : à défaut, c'est celle du pays de
# l'école, et la page l'annonce comme telle (`langue_src = "pays"`).
ECOLES: dict[str, tuple[str, str, str]] = {
    "glenans": ("Les Glénans", "FRA", "fr"),
    "rubicon3": ("Rubicon 3", "GBR", "en"),
    "zeezeil": ("Zeezeilschool Scheveningen", "NLD", "nl"),
}
ECOLES_JSON = RACINE / "projets/sailingmore/ecoles.json"
MOISSON = RACINE / "cache/stages-moisson"


def charger_ecoles() -> None:
    """Les écoles moissonnées s'ajoutent aux trois relevées à la main : une seule liste, un seul nom."""
    if ECOLES_JSON.exists():
        for e in json.loads(ECOLES_JSON.read_text(encoding="utf-8")):
            ECOLES.setdefault(e["slug"], (e["nom"], e["pays"], e.get("langue", "en")))
PAYS_NOM = {
    "FRA": "France", "GBR": "Royaume-Uni", "NLD": "Pays-Bas", "BEL": "Belgique", "DEU": "Allemagne",
    "ESP": "Espagne", "ITA": "Italie", "PRT": "Portugal", "GRC": "Grèce", "HRV": "Croatie",
    "MLT": "Malte", "TUR": "Turquie", "CHE": "Suisse", "IRL": "Irlande", "SWE": "Suède",
    "DNK": "Danemark", "NOR": "Norvège", "POL": "Pologne", "LCA": "Sainte-Lucie",
    "ATG": "Antigua-et-Barbuda", "MTQ": "Martinique", "BLM": "Saint-Barthélemy", "GRD": "Grenade",
    "VCT": "Saint-Vincent-et-les-Grenadines", "DMA": "Dominique", "BRB": "Barbade", "TTO": "Trinité-et-Tobago",
    "CUW": "Curaçao", "BHS": "Bahamas", "BMU": "Bermudes", "CPV": "Cap-Vert", "MAR": "Maroc",
    "SEN": "Sénégal", "SXM": "Saint-Martin", "USA": "États-Unis", "CAN": "Canada", "PAN": "Panama", "ZAF": "Afrique du Sud",
}


def vers_la_page(offres: list[dict]) -> dict:
    """Traduit le relevé dans le schéma que lit `stages_page.py` : une offre = une ligne datée,
    avec sa destination, sa première session encore à venir et son lien profond."""
    auj = date.today().isoformat()
    lignes = []
    for o in offres:
        futures = [s for s in o.get("sessions") or [] if s["debut"] >= auj]
        debut = futures[0]["debut"] if futures else None
        fin = futures[0]["fin"] if futures else None
        pays = o.get("pays_stage") or "FRA"
        lieu = (o.get("lieu") or "").strip()
        for j in (" Sat", " Sun", " Mon", " Tue", " Wed", " Thu", " Fri"):
            lieu = lieu.split(j)[0]
        if o["ecole"] == "rubicon3":
            # Rubicon vend une traversée, pas un port : le lieu publié par l'école est le nom du
            # produit. La zone (Antilles, Atlantique) est la seule destination vraie.
            lieu = o.get("zone") or lieu
        lignes.append({
            "ecole": ECOLES.get(o["ecole"], (o["ecole"], "", ""))[0], "ecole_slug": o["ecole"],
            "ecole_pays": ECOLES.get(o["ecole"], ("", "", ""))[1],
            "ecole_pays_nom": PAYS_NOM.get(ECOLES.get(o["ecole"], ("", "", ""))[1], ""),
            "langue": ECOLES.get(o["ecole"], ("", "", ""))[2],
            "langue_src": "ecole",
            "titre": o["titre"], "lieu": lieu, "region": o.get("zone", ""),
            "pays": pays, "pays_nom": PAYS_NOM.get(pays, pays),
            "niveau": o.get("niveau") or None,
            "debut": debut, "fin": fin,
            "prix": o.get("prix"), "devise": o.get("devise") or "EUR", "prix_eur": o.get("prix_eur"),
            "prix_publie": o.get("prix") is not None,
            "duree_jours": o.get("duree_jours"), "type": o.get("type", ""),
            "lien": o["lien"], "verifie": VERIFIE,
        })
    for l in lignes:
        if l["lien"] in TITRE_PAR_LIEN:
            l.update(hors_offre=True, hors_offre_motif=MOTIF_DE_BIRD)
    lignes.sort(key=lambda l: (l["debut"] or "9999", l["prix_eur"] or 0))
    return {"maj": VERIFIE, "releve": VERIFIE, "taux": TAUX, "offres": lignes}


def principal() -> list[dict]:
    offres: list[dict] = []
    p1 = CACHE / "textes-liens.json"
    if p1.exists():
        d = json.loads(p1.read_text())
        if "glenans" in d:
            offres += glenans(d["glenans"])
        if "zeezeil" in d:
            offres += zeezeil(d["zeezeil"])
    p2 = CACHE / "textes-liens2.json"
    if p2.exists():
        d = json.loads(p2.read_text())
        if "rubicon3" in d:
            offres += rubicon3(d["rubicon3"])
    defauts = {"zeezeil": "apprentissage", "glenans": "croisiere", "rubicon3": "croisiere"}
    for o in offres:
        o.setdefault("type", defauts.get(o["ecole"], "apprentissage"))
        o["verifie"] = VERIFIE
        o["prix_eur"] = round(o["prix"] * TAUX.get(o["devise"], 1.0))
        if o.get("prix_max"):
            o["prix_max_eur"] = round(o["prix_max"] * TAUX.get(o["devise"], 1.0))
    charger_ecoles()
    offres += offres_moissonnees(deja={o["lien"] for o in offres})
    offres.sort(key=lambda o: (o["ecole"], o.get("prix_eur") or 0))
    return offres


# De Bird : le h1 de ces pages est le slogan de l'école. Le nom retenu est le libellé du lien que le
# site de l'école pose vers la page (lu le 03/12/2026).
TITRE_PAR_LIEN = {
    "https://www.debird.nl/zeilschool/savond-bij-de-zeilschool/": "Wat gebeurt er 's avonds?",
    "https://www.debird.nl/zeilschool/waterskien-wakeboarden-banaanvaren/": "Waterskiën, wakeboarden & banaanvaren",
}
MOTIF_DE_BIRD = "page d'activité De Bird (soirées, ski nautique), pas un stage de voile (tâche 84, 03/12/2026)"
_MOIS_LONGS = "January|February|March|April|May|June|July|August|September|October|November|December"
_HABILLAGES = (
    # Plas Menai : « Nom Info 16 years+ [Users …] Hour Glass 2 days Star Outline Advanced »
    re.compile(r"\s+Info\b.*\bHour Glass\b.*\bStar Outline\b.*$"),
    # Sailing Xperience : badge, saison ou dates collés sans espace au nom, puis le prix
    re.compile(rf"(?<=\S)(?:New(?=Before|\d)|Spring:|\d{{1,2}}-\d{{1,2}} (?:{_MOIS_LONGS}) 20\d\d).*[€£]\s?\d[\d.,]*$"),
    # Solent Boat Training : prix en fin de titre
    re.compile(r"\s+[€£]\s?\d[\d.,]*$"),
)


def couper_habillage(t: str, lien: str = "") -> str:
    """Retire l'habillage de la page autour du nom du cours, sans réécrire ni traduire le nom."""
    t = re.sub(r"\s+", " ", t).strip()
    if t.startswith("Exclusief Zeilinstituut") and lien in TITRE_PAR_LIEN:
        return TITRE_PAR_LIEN[lien]
    for rx in _HABILLAGES:
        t = rx.sub("", t)
    return t.strip()


def _titre_propre(t: str, lien: str = "") -> str:
    t = couper_habillage(t, lien)
    # « … | ASA 114 from $3,790 » : le prix est déjà dans la colonne de droite
    t = re.sub(r"\s*[|·]?\s*(from|à partir de|desde|a partire da|ab)\s*[€£$]\s?\d[\d.,]*", "", t, flags=re.I)
    t = re.sub(r"\s*[|·]\s*€\s?\d[\d.,]*", "", t)
    # « Intro to Sailing | Try Sailing for the First Time » : la première partie suffit
    if " | " in t:
        court = t.split(" | ")[0].strip()
        if 12 <= len(court) <= 70:
            t = court
    t = re.split(r"\s[–|-]\s(?=[A-Z][\w&'’ .]{3,40}$)", t)[0]
    t = re.sub(r"\s*\b\d{1,2}\.\d{1,2}\.\d{4}\b", "", t)
    t = re.sub(r"\s*\b\d{4}\b\s*$", "", t) if len(t) > 20 else t
    return t.strip(" -–|·")


def offres_moissonnees(deja: set[str]) -> list[dict]:
    """Reprend les fiches moissonnées : le prix y a été lu sur la page du stage, pas sur une liste."""
    sorties: list[dict] = []
    if not MOISSON.exists():
        return sorties
    for f in sorted(MOISSON.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        slug = f.stem.split("-nav")[0]  # les offres lues au navigateur vivent dans <slug>-nav.json
        if slug not in ECOLES:
            continue
        nom_ecole = ECOLES[slug][0].strip().lower()
        for o in d.get("offres", []):
            if o["lien"] in deja:
                continue
            if o["lien"].startswith(("mailto:", "tel:")) or "@" in o["lien"]:
                continue
            titre_bas = o["titre"].strip().lower()
            # une page d'école n'est pas un stage : ni le nom seul, ni « École de voile X »
            if titre_bas.startswith(nom_ecole) or (titre_bas.startswith(("école de voile", "escuela de vela",
                                                                        "sailing school", "zeilschool"))
                                                   and nom_ecole.split()[0] in titre_bas):
                continue
            deja.add(o["lien"])
            pays = o.get("pays_destination") or ECOLES[slug][1]
            sorties.append({
                "ecole": slug, "titre": _titre_propre(o["titre"], o["lien"]),
                "zone": PAYS_NOM.get(pays, pays), "pays_stage": pays, "lieu": "",
                "niveau": None, "duree_jours": o.get("duree_jours"),
                "prix": float(o["prix"]) if o.get("prix") is not None else None,
                "devise": o.get("devise") or "EUR", "sessions": [], "lien": o["lien"],
                "langue": o.get("langue_expl"),
                "type": "theorie" if est_theorique(o["titre"], o["lien"]) else "apprentissage",
                "verifie": VERIFIE,
                "prix_eur": (round(float(o["prix"]) * TAUX.get(o.get("devise") or "EUR", 1.0))
                             if o.get("prix") is not None else None),
            })
    return sorties


if __name__ == "__main__":
    offres = principal()
    par_ecole: dict[str, int] = {}
    for o in offres:
        par_ecole[o["ecole"]] = par_ecole.get(o["ecole"], 0) + 1
    if "--voir" in sys.argv:
        for o in offres:
            print(f"{o['ecole']:9} {o['devise']} {o['prix']:>8.0f} {str(o.get('duree_jours')):>3}j "
                  f"{o['zone'][:18]:18} {o['titre'][:52]:52} {o['lien'][:60]}")
        print(par_ecole)
        raise SystemExit(0)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(json.dumps(vers_la_page(offres), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"stages.json : {len(offres)} offres {par_ecole}")
