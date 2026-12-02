#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 45 : marque info:true des pages d'information déjà `hors_offre` qui portent un prix, une date ou
une durée ramassés sur la page (tarifs, prérequis, port, annulation, catalogue, calendrier, adhésion).
Liste nominative (école, titre). Rien n'est supprimé, aucune autre valeur n'est touchée.
Retour : retirer `info` des entrées qui portent `info_src: "tache45"`."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "projets/sailingmore/stages.json"
S = "Solent Boat Training"
PAGES = {
    ("Segelschule Grosse Freiheit", "Termine & Kursplan"),
    ("Oltremare Vela", "Costo dei Corsi"),
    ("Sailway", "Titulaciones Archivos"),
    ("Sailway", "Experiencias Archivos"),
    ("Sailway", "Bono Regalo Archivos"),
    (S, "Next Step After My Powerboat Training Course-Solent Boat Training"),
    (S, "Next Step After Motorboat Course"),
    (S, "Next Step After Yacht Sailing Course"),
    (S, "Powerboat Pre Course Requirements"),
    (S, "Motor Cruising Pre Course Requirements"),
    (S, "Sail Cruising Pre Course Requirements"),
    (S, "Pre Course Requirements"),
    (S, "Postage Payment"),
    (S, "Course Cancellation Summary & Our Policies"),
    ("Tip Top Sailing", "Tarieven zeezeilen met Tip Top Sailing de Noordzee over"),
    ("Urban Truant", "RYA Motorboat Courses"),
    ("Vent du Large", "Adhésion à l'association"),
}

brut = F.read_text(encoding="utf-8")
d = json.loads(brut)
n = 0
for o in d["offres"]:
    if (o.get("ecole"), o.get("titre")) in PAGES and o.get("hors_offre") and not o.get("info"):
        o["info"] = True
        o["info_src"] = "tache45"
        n += 1
if n:
    F.with_name("stages.json.bak-avant-45").write_text(brut, encoding="utf-8")
    indent = len(brut.split("\n")[1]) - len(brut.split("\n")[1].lstrip())
    F.write_text(json.dumps(d, ensure_ascii=False, indent=indent or None)
                 + ("\n" if brut.endswith("\n") else ""), encoding="utf-8")
print("info posé :", n)
