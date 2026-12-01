#!/usr/bin/env python3
"""Relevé des stages de kite, wingfoil, planche à voile et pump foil (tâche 17, 01/12/2026).

Seul écrivain de `projets/sailingmore/stages-ajout-disciplines-2026-11-29.json`, lu par `stages_page.charger()`.
Chaque ligne porte la phrase relevée sur la page de l'école elle-même (jamais une plateforme ni un office de
tourisme). Le script relit chaque page : une offre n'est écrite, avec la date du jour, que si le passage cité
s'y trouve encore mot pour mot (aux espaces près). Sinon elle est écartée et nommée à l'écran.

    python3 scripts/stages_glisse_releve.py
"""
from __future__ import annotations

import html
import json
import re
import subprocess
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "projets/sailingmore/stages-ajout-disciplines-2026-11-29.json"
BASE = RACINE / "projets/sailingmore/stages.json"

PAYS = {"FRA": ("France", "fr"), "ESP": ("Espagne", "es"), "ITA": ("Italie", "it"), "CHE": ("Suisse", "de"),
        "DEU": ("Allemagne", "de"), "GBR": ("Royaume-Uni", "en")}

# slug : (nom, pays, ville, région, lat, lon — centre de la commune)
ECOLES = {
    "kitepulsion-la-franqui": ("Kitepulsion", "FRA", "La Franqui (Leucate)", "Occitanie", 42.94, 3.03),
    "mf-kite-hyeres": ("MF Kite", "FRA", "Hyères", "Provence-Alpes-Côte d'Azur", 43.04, 6.13),
    "chatel-kite-school": ("Chatel Kite School", "FRA", "Châtelaillon-Plage", "Nouvelle-Aquitaine", 46.07, -1.09),
    "kitespirit": ("KiteSpirit", "FRA", "Quiberon", "Bretagne", 47.50, -3.12),
    "wind-oleron-club": ("Wind Oléron Club", "FRA", "Dolus-d'Oléron", "Nouvelle-Aquitaine", 45.90, -1.20),
    "voile-fromentine": ("École municipale de voile de Fromentine", "FRA", "Fromentine", "Pays de la Loire", 46.89, -2.14),
    "cn-pornic": ("Club nautique de Pornic", "FRA", "Pornic", "Pays de la Loire", 47.11, -2.10),
    "cn-ile-tudy": ("Centre nautique de l'Île-Tudy", "FRA", "Île-Tudy", "Bretagne", 47.84, -4.17),
    "ocean-players": ("Ocean Players", "FRA", "Longeville-sur-Mer", "Pays de la Loire", 46.40, -1.50),
    "kitefun-tarifa": ("Kitefun Tarifa", "ESP", "Tarifa", "Andalousie", 36.01, -5.60),
    "alex-pastor-kite-club": ("Alex Pastor Kite Club", "ESP", "Tarifa", "Andalousie", 36.01, -5.60),
    "proboarder-reschen": ("Proboarder Lake Reschen", "ITA", "Graun im Vinschgau (lac de Reschen)", "Trentin-Haut-Adige", 46.81, 10.54),
    "campione-univela": ("Campione Univela", "ITA", "Campione del Garda", "Lombardie", 45.75, 10.75),
    "kitesailing-silvaplana": ("Swiss Kitesurf (kitesailing.ch)", "CHE", "Silvaplana", "Grisons", 46.46, 9.80),
    "dswc-docklands": ("Docklands Sailing and Watersports Centre (DSWC)", "GBR", "Londres", "Angleterre", 51.49, -0.02),
    "carsington-sc": ("Carsington Sailing Club", "GBR", "Carsington Water", "Angleterre", 53.06, -1.63),
    "northern-kites": ("Northern Kites", "GBR", "West Kirby", "Angleterre", 53.37, -3.18),
    "sup-staffelsee": ("SUP & Foil Staffelsee", "DEU", "Seehausen am Staffelsee", "Bavière", 47.69, 11.19),
    "wsc-steinhuder-meer": ("Wassersport Center Steinhuder Meer", "DEU", "Neustadt am Rübenberge (Steinhuder Meer)", "Basse-Saxe", 52.47, 9.35),
    "uerdinger-sv-08": ("Uerdinger SV 08", "DEU", "Krefeld-Uerdingen", "Rhénanie-du-Nord-Westphalie", 51.35, 6.64),
}

U = {
    "kitepulsion": "https://www.kitepulsion.com/",
    "mfkite": "https://www.mfkite.com/tarifs",
    "chatel": "https://chatelkiteschool.com/tarifs/",
    "kitespirit": "https://www.ecole.kite-spirit.com/ecole-kitespirit/tarifs-formules/",
    "oleron": "https://www.wind-oleron-club.fr/wing-foil/",
    "fromentine": "https://emv.nautisme-fromentine.fr/tarifs/",
    "pornic": "https://cnpornic.com/tarifs/",
    "tudy": "https://www.centre-nautique-ile-tudy.fr/stages-ecole-voile-bretagne-prix.html",
    "ocean": "http://www.oceanplayers.fr/activites/planche-voile/",
    "kfk": "https://kitefuntarifa.com/en/kitesurf-courses-tarifa/",
    "kfw": "https://kitefuntarifa.com/en/wing-foil-courses-tarifa/",
    "pastor": "https://alexpastorkiteclub.com/wingfoil/",
    "reschen": "https://kiteboarding-reschen.eu/en/prices/",
    "univela": "https://www.campioneunivela.it/en/courses/wingfoil/",
    "silvaplana": "https://kitesailing.ch/en/services/foilkite-course",
    "dswc": "https://www.dswc.org/product/rya-start-windsurfing/",
    "carsington": "https://www.carsingtonsailingclub.co.uk/training/price-list-for-current-training",
    "northern": "https://www.northernkites.co.uk/pages/pumpfoil-lessons",
    "staffelsee": "https://sup-staffelsee.de/foil_pump_kurs_verleih/",
    "steinhude": "https://steinhudermeer.surfers-p.de/pumpfoilen-lernen",
    "usv": "https://www.usv-08.de/de/breitensport/Trendsport/pump-foilen/",
}

# (école, discipline, titre, prix, devise, jours ou None, durée telle que dite, page, passages à retrouver)
OFFRES = [
    ("kitepulsion-la-franqui", "kite", "Kite : séance collective de 3 h (hors saison)", 130, "EUR", None, "3 h", "kitepulsion",
     ["le tarif de 130€/personne (Hors saison)", "séance collective de 3 heures"]),
    ("mf-kite-hyeres", "kite", "Stage de kite semaine, 5 cours du lundi au vendredi (hors saison)", 500, "EUR", 5, "5 cours", "mfkite",
     ["Stage Semaine (5c) 5 cours du lundi au vendredi H.S 500€", "Stage Semaine Kitesurf"]),
    ("mf-kite-hyeres", "wingfoil", "Stage de wingfoil semaine, 5 cours du lundi au vendredi (hors saison)", 500, "EUR", 5, "5 cours", "mfkite",
     ["Stage Semaine (5c) 5 cours du lundi au vendredi H.S 500€", "Stage Semaine Wingfoil"]),
    ("chatel-kite-school", "kite", "Kite : 1 cours d'initiation de 3 h (basse saison)", 130, "EUR", None, "3 h", "chatel",
     ["Kitesurf (Cours)", "1 cours d’initiation 3h 130 € 140 €"]),
    ("chatel-kite-school", "kite", "Kite : 5 cours d'initiation de 3 h (basse saison)", 650, "EUR", None, "5 × 3 h", "chatel",
     ["5 cours d’initiation 3h 650 € 700 €"]),
    ("chatel-kite-school", "wingfoil", "Wingfoil : 1 cours d'initiation de 2 h (basse saison)", 130, "EUR", None, "2 h", "chatel",
     ["Wingfoil", "1 cours d’initiation 2h 130 € 140 €"]),
    ("kitespirit", "kite", "Stage de kite, 3 séances d'environ 3 h 30 (hors juillet-août)", 330, "EUR", None, "3 séances", "kitespirit",
     ["Stages kitesurf hors saison", "3 séances : 330 €"]),
    ("kitespirit", "wingfoil", "Stage de wingfoil, 1 séance d'environ 3 h (hors juillet-août)", 110, "EUR", None, "3 h", "kitespirit",
     ["Stages wingfoil hors saison", "1 séances : 110 €"]),
    ("wind-oleron-club", "wingfoil", "Stage de wingfoil 3 jours, adhésion comprise (2 personnes minimum)", 352, "EUR", 3, "3 jours", "oleron",
     ["Stage 3 jours (minimum 2 personnes) : 352 € / personne (adhésion comprise)"]),
    ("voile-fromentine", "wingfoil", "Wingfoil / windfoil : initiation 3 jours", 368, "EUR", 3, "3 jours", "fromentine",
     ["Wingfoil / Windfoil - Initiation - 3 jours 368 €"]),
    ("voile-fromentine", "planche", "Planche à voile : initiation 3 jours", 118, "EUR", 3, "3 jours", "fromentine",
     ["Planche à voile Découverte - Séance à l'unité 41 € Initiation - 3 jours 118 €"]),
    ("cn-pornic", "planche", "Stage de planche à voile 5 jours (tarif 2026)", 167, "EUR", 5, "5 jours", "pornic",
     ["Stages 5 jours Tarifs 2026", "Planche à voile 167 €"]),
    ("cn-ile-tudy", "planche", "Stage planche à voile initiation (dès 14 ans)", 210, "EUR", None, "stage", "tudy",
     ["Planche à voile initiation (à partir de 14 ans) : 210 €"]),
    ("ocean-players", "planche", "Stage de planche à voile, 5 séances de 2 h (hors licence)", 155, "EUR", None, "5 × 2 h", "ocean",
     ["5 séances de 2 heures", "155€ (+ 14,50€ de licence FFV"]),
    ("kitefun-tarifa", "kite", "Cours de kite en groupe, 3 jours de 3 h", 225, "EUR", 3, "3 jours", "kfk",
     ["Group kitesurf course in Tarifa 25€ 3h 225€ 375€"]),
    ("kitefun-tarifa", "wingfoil", "Cours particulier de wingfoil, 2 h", 150, "EUR", None, "2 h", "kfw",
     ["Kind of course 2h 4h 6h Wing Course 150€ 280€ 420€"]),
    ("alex-pastor-kite-club", "wingfoil", "Cours de wingfoil en groupe (3 ou 4 élèves), à partir de, l'heure", 30, "EUR", None, "1 h", "pastor",
     ["GROUP WINGFOIL COURSE From 30€ /hour"]),
    ("proboarder-reschen", "kite", "Kite : cours débutant, 8 h sur 2 jours", 275, "EUR", 2, "2 jours", "reschen",
     ["Beginner Course 8 hours (2 days) 275€"]),
    ("proboarder-reschen", "wingfoil", "Wingfoil : cours d'essai de 3 à 4 h", 145, "EUR", 1, "1 jour", "reschen",
     ["Trial Course 3-4 hours (1 day) 145€"]),
    ("proboarder-reschen", "wingfoil", "Wingfoil : cours débutant, 6 à 8 h sur 2 jours", 280, "EUR", 2, "2 jours", "reschen",
     ["Beginner Course 6-8 hours (2 days) 280€"]),
    ("campione-univela", "wingfoil", "Wingfoil : cours débutant, 2 séances en groupe (+ 20 € d'adhésion)", 280, "EUR", None, "2 séances", "univela",
     ["Two group sessions", "Price: €280 + €20 membership and insurance"]),
    ("kitesailing-silvaplana", "kite", "Kite à caissons et foil : cours particulier d'1 h", 250, "CHF", None, "1 h", "silvaplana",
     ["1 Person 1 Hour CHF 250.-"]),
    ("dswc-docklands", "planche", "Planche à voile : RYA Start Windsurfing, week-end de 2 jours", 295, "GBP", 2, "2 jours", "dswc",
     ["run over two days on a weekend", "£ 295"]),
    ("carsington-sc", "planche", "Planche à voile : RYA Start Windsurfing, 2 jours (non-membres)", 210, "GBP", 2, "2 jours", "carsington",
     ["RYA Start Windsurfing (2 Day course) £210 £180"]),
    ("carsington-sc", "wingfoil", "Wing : RYA Wingsurfing, 3 h (non-membres)", 95, "GBP", None, "3 h", "carsington",
     ["RYA Wingsurfing - 3 hours £95 £90"]),
    ("northern-kites", "pumpfoil", "Pumpfoil : première leçon de 2 h (2 personnes au plus)", 99, "GBP", None, "2 h", "northern",
     ["Intro to pumpfoil £99 pp 2 Hours Max 2 people"]),
    ("sup-staffelsee", "pumpfoil", "Pumpfoil : cours de 3 h, débutants et confirmés", 119, "EUR", None, "3 h", "staffelsee",
     ["3h PUMP FOIL KURS", "Kurszeit: 3 Stunden Theorie & Praxis Preis: 119€"]),
    ("sup-staffelsee", "pumpfoil", "Pumpfoil : camp débutant de 2 jours, matériel compris", 279, "EUR", 2, "2 jours", "staffelsee",
     ["2 Tage PUMP FOIL CAMP für Einsteiger", "Preis: 279€ inkl. Material"]),
    ("wsc-steinhuder-meer", "pumpfoil", "Pumpfoil : module 1, 2 h de cours particulier, matériel compris", 200, "EUR", None, "2 h", "steinhude",
     ["Pumpfoil-Kurs – Modul 1", "2h 1:1-Coaching inkl. Material. € 200,00"]),
    ("uerdinger-sv-08", "pumpfoil", "Pumpfoil : cours d'initiation du club, une participation (non-membres)", 60, "EUR", None, "1 séance", "usv",
     ["Der Pumpfoil-Starterkurs", "Einmalige Teilnahme (Externe): 60,00 €"]),
]


def aplat(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def lire(url: str) -> str:
    brut = subprocess.run(["curl", "-sfL", "--max-time", "30", "-A", "Mozilla/5.0", url],
                          capture_output=True).stdout.decode("utf-8", "replace")
    t = re.sub(r"<(script|style|svg|noscript)\b.*?</\1>", " ", brut, flags=re.S | re.I)
    return aplat(html.unescape(re.sub(r"<[^>]+>", " ", t)))


def main() -> int:
    base = json.loads(BASE.read_text(encoding="utf-8"))
    ancien = json.loads(SORTIE.read_text(encoding="utf-8")) if SORTIE.exists() else {"offres": []}
    taux = base.get("taux") or {}
    jour = date.today().isoformat()
    pages = {k: lire(u) for k, u in U.items()}
    sortie, ecartees = [], []
    for slug, disc, titre, prix, devise, jours, duree, cle, passages in OFFRES:
        manque = [p for p in passages if aplat(p) not in pages[cle]]
        if manque:
            ecartees.append((slug, titre, manque))
            continue
        nom, pays, ville, region, lat, lon = ECOLES[slug]
        o = {"ecole": nom, "ecole_slug": slug, "ecole_pays": pays, "ecole_pays_nom": PAYS[pays][0],
             "langue": PAYS[pays][1], "langue_src": "pays", "titre": titre, "discipline": disc,
             "lieu": ville, "region": region, "pays": pays, "pays_nom": PAYS[pays][0], "debut": None, "fin": None,
             "prix": float(prix), "devise": devise, "prix_publie": True, "prix_releve": float(prix),
             "duree_jours": jours, "duree_texte": duree, "type": "apprentissage", "lien": U[cle],
             "verifie": jour, "lat": lat, "lon": lon, "precision": "ville",
             "source": "tache 17, 01/12/2026",
             "prix_source": {"phrase": " … ".join(passages), "url": U[cle], "controle": jour,
                             "methode": "curl, passage retrouvé dans le texte de la page"}}
        # `taux` de la base : multiplicateur vers l'euro pour GBP et CHF (2499 GBP × 1,194 = 2984 €).
        o["prix_eur"] = o["prix_releve_eur"] = round(prix * (1 if devise == "EUR" else taux[devise]))
        sortie.append(o)
    # L'unique offre du 29/11 venait d'un office de tourisme, pas de l'école : gardée, non affichée.
    for o in ancien.get("offres", []):
        if "tourisme-occitanie.com" in (o.get("lien") or ""):
            sortie.append({**o, "hors_offre": True,
                           "hors_offre_motif": "tâche 17 : prix relevé chez un office de tourisme, pas sur le site de l'école"})
    SORTIE.write_text(json.dumps({
        "date": jour,
        "note": "Kite, wingfoil, planche à voile, pumpfoil. Écrit par scripts/stages_glisse_releve.py : ne pas éditer à la main.",
        "offres": sortie}, ensure_ascii=False, indent=1), encoding="utf-8")
    actives = [o for o in sortie if not o.get("hors_offre")]
    for d in ("kite", "wingfoil", "planche", "pumpfoil"):
        lot = [o for o in actives if o["discipline"] == d]
        print(f"{d} : {len(lot)} offres, {len({o['ecole_slug'] for o in lot})} écoles")
    print(f"total : {len(actives)} offres, {len({o['ecole_slug'] for o in actives})} écoles ; écartées : {len(ecartees)}")
    for e in ecartees:
        print("  écartée :", e)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
