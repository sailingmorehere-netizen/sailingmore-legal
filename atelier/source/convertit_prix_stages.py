#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Conversion en euros des prix des stages.

Sans option : contrôle. Sort 1 si, dans stages.json ou un fichier d'ajout, un `prix_eur` s'écarte de plus de
4 % de la conversion de `prix` (cas réel : 895 £ recopiés en « 895 € »). Un `prix_eur` vide n'est pas une faute.
--corrige : recalcule les `prix_eur` fautifs de stages.json avec son champ `taux`. `prix` et `devise`
(le montant publié par l'école) ne changent jamais.
"""
import json
import sys
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent.parent / "projets/sailingmore"
USD = 0.918  # 1 USD en euros : BCE, taux de référence du 30/11/2026 (1 EUR = 1,0894 USD)
DIVISEURS = {"HUF", "RON"}  # dans `taux`, ces deux devises sont exprimées « pour 1 euro »
# Devises absentes de `taux` : sert au seul contrôle (BCE 30/11/2026), jamais à écrire un montant.
CONTROLE_SEUL = {"SEK": 0.0890, "DKK": 0.1338, "NOK": 0.0933, "PLN": 0.2235}
TOLERANCE = 0.04


def attendu(o, taux):
    d, p = o.get("devise"), o.get("prix")
    t = taux.get(d) or CONTROLE_SEUL.get(d)
    if not t or p in (None, ""):
        return None
    return p / t if d in DIVISEURS else p * t


def fautes(offres, taux):
    for o in offres:
        if o.get("prix_eur") in (None, ""):
            continue
        a = attendu(o, taux)
        if a is None:
            if o.get("prix") not in (None, ""):
                yield o, None  # devise sans taux : le montant en euros n'est pas vérifiable
        elif abs(o["prix_eur"] - a) > max(2, TOLERANCE * a):
            yield o, a


def main():
    base = DOSSIER / "stages.json"
    texte = base.read_text(encoding="utf-8")
    d = json.loads(texte)
    taux = d["taux"]
    if "--corrige" in sys.argv:
        taux.setdefault("USD", USD)
        n = 0
        for o, a in list(fautes(d["offres"], taux)):
            if a is not None and o["devise"] in taux:
                print(f"{o['ecole']} | {o['titre']} | {o['prix']} {o['devise']} : {o['prix_eur']} € -> {round(a)} €")
                o["prix_eur"] = round(a)
                n += 1
        # même mise en forme que le fichier d'origine (indentation, fin de ligne)
        lignes = texte.split("\n", 2)
        retrait = len(lignes[1]) - len(lignes[1].lstrip(" ")) if len(lignes) > 1 else 0
        sortie = json.dumps(d, ensure_ascii=False, indent=retrait or None,
                            separators=None if retrait else (",", ":"))
        base.write_text(sortie + ("\n" if texte.endswith("\n") else ""), encoding="utf-8")
        print(f"{n} montant(s) corrigé(s)")
    total = 0
    for f in [base, *sorted(DOSSIER.glob("stages-ajout-*.json"))]:
        x = json.loads(f.read_text(encoding="utf-8"))
        for o, a in fautes(x if isinstance(x, list) else x.get("offres", []), taux):
            total += 1
            print(f"FAUTE {f.name} : {o.get('ecole')} | {o.get('titre')} | {o.get('prix')} {o.get('devise')} "
                  f"affiché {o.get('prix_eur')} € (attendu {'taux absent' if a is None else round(a)})")
    print("OK" if not total else f"{total} conversion(s) fausse(s)")
    return 1 if total else 0


sys.exit(main())
