#!/usr/bin/env python3
"""Tâche 91 : passe bateaux_cotes.json de prix_moyen_eur à deux prix (neuf, occasion) + profil.
Aucun prix n'est inventé : sans source lisible, null + prix_note."""
import json
from pathlib import Path

P = Path(__file__).resolve().parent / "bateaux_cotes.json"
d = json.loads(P.read_text(encoding="utf-8"))
NOTE_CLASSE = ("neuf : tarif de classe/constructeur non lu en ligne le 02/12/2026 (page sans prix lisible) ; "
               "occasion : les sites d'annonces refusent la lecture automatique (HTTP 403), aucune médiane calculable. "
               "Aucun chiffre sans source.")
NOTE_SUR_MESURE = ("neuf : construction sur mesure, aucun tarif public ; occasion : ventes rares et non publiques, "
                   "aucune annonce médiane. Budgets de presse non sourcés exclus.")
NOTE_X35 = ("neuf : le constructeur ne publie plus de tarif de ce modèle ; occasion : l'annonce X-Yachts relevée le "
            "02/12/2026 indique « Sold » et les sites d'annonces refusent la lecture automatique, aucune médiane calculable.")
profils = {
    "x35":     dict(milieu=["cotier", "large"], equipage="equipage", usage=["regate", "balade"], niveau=2, hivernage="requis", entretien="eleve", ticket="lourd", public="croisière-régate"),
    "hobie16": dict(milieu=["lac", "cotier"], equipage="equipage", usage=["balade", "regate"], niveau=1, hivernage="non", entretien="faible", ticket="moyen", public="école, régate, plage"),
    "laser":   dict(milieu=["lac", "cotier"], equipage="solo", usage=["regate", "balade"], niveau=0, hivernage="non", entretien="faible", ticket="leger", public="école, régate"),
    "49er":    dict(milieu=["lac", "cotier"], equipage="equipage", usage=["regate"], niveau=3, hivernage="non", entretien="moyen", ticket="moyen", public="régate, haut niveau"),
    "iqfoil":  dict(milieu=["lac", "cotier"], equipage="solo", usage=["regate"], niveau=2, hivernage="non", entretien="moyen", ticket="moyen", public="régate, foil"),
    "kite":    dict(milieu=["lac", "cotier"], equipage="solo", usage=["balade", "regate"], niveau=1, hivernage="non", entretien="faible", ticket="leger", public="loisir, foil"),
    "wing":    dict(milieu=["lac", "cotier"], equipage="solo", usage=["balade"], niveau=1, hivernage="non", entretien="faible", ticket="leger", public="loisir, foil"),
    "imoca":   dict(milieu=["large"], equipage="equipage", usage=["regate"], niveau=3, hivernage="requis", entretien="tres_eleve", ticket="projet", public="course au large"),
    "ultim":   dict(milieu=["large"], equipage="equipage", usage=["regate"], niveau=3, hivernage="requis", entretien="tres_eleve", ticket="projet", public="course au large"),
}
for slug, b in d["bateaux"].items():
    b.pop("prix_moyen_eur", None)
    b.pop("prix_note", None)
    b.update(prix_neuf_eur=None, prix_neuf_source=None, prix_occasion_eur=None, prix_occasion_source=None,
             prix_date="2026-12-02",
             prix_note=NOTE_X35 if slug == "x35" else NOTE_SUR_MESURE if slug in ("imoca", "ultim") else NOTE_CLASSE)
    b["profil"] = profils[slug]
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(d["bateaux"]), "bateaux migrés")
