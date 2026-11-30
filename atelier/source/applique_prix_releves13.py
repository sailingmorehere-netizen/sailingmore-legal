# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 13 (30/11/2026) : publie les prix relevés que la page `lien` confirme, relue ce jour.
Non retenus : Pro-yacht (404), Vega « Egyéni kurzus » (tarif par jour, bateau en sus),
Hetényi (prix conditionnel de préinscription), Sail4You (montant absent). Rejouable."""
import json

F = 'projets/sailingmore/stages.json'
# (lien, titre) -> montant en devise lu sur la page
DB = 'https://delbalatonivitorlas.hu/vitorlas-tanfolyam-arak/'
SA = 'https://www.skipper-academy.ro/lista-de-preturi/'
CONFIRMES = {
    (DB, 'Vitorlás alaptanfolyam'): 225000,
    (DB, 'Vitorlás + motorcsónak (kombinált)'): 285000,
    (DB, 'Kiscsoportos gyakorlat - haladó'): 160000,
    ('https://redlotus-sailing.ro/cursuri-navigatie/', 'Curs intensiv categoria S (vela)'): 1200,
    (SA, 'Sailcamp (3 zile, Limanu)'): 2450,
    (SA, 'Sailing 5 zile + CD + radio'): 6750,
}

raw = open(F, encoding='utf-8').read()
d = json.loads(raw)
FMT = next(((ea, ind, fin) for ea in (False, True) for ind in (2, 1, 0, None) for fin in ('', '\n')
            if json.dumps(d, ensure_ascii=ea, indent=ind) + fin == raw), None)
if FMT is None:
    raise SystemExit('format non reproductible, je n ecris rien')
n = 0
for o in d['offres']:
    p = CONFIRMES.get((o.get('lien'), o.get('titre')))
    if p is None or o.get('prix_eur') is not None or o.get('prix_releve') != p:
        continue
    # `taux` = unités de devise pour 1 euro
    o.update(prix=p, prix_eur=round(p / d['taux'][o['devise']]), prix_publie=True, controle='oui')
    assert o['prix_eur'] == o['prix_releve_eur'], o['titre']
    n += 1
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=FMT[0], indent=FMT[1]) + FMT[2])
print(n, 'prix publiés')
