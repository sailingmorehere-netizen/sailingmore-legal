# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 37 : prix lus le 02/12/2026 sur la page `lien` de l'offre (relevé : outils_prix/releve.py).
Règle (celle de la tâche 60) : prix affiché pour cette offre ; tarif horaire, acompte, frais annexes,
remise conditionnelle exclus ; page-catalogue = plus bas prix de cours affiché ; prix_eur converti avec
d['taux'] (HUF/RON divisés, GBP/CHF/USD multipliés). Titre différent -> ignorée. Rejouable."""
import json

F = 'projets/sailingmore/stages.json'
raw = open(F, encoding='utf-8').read()
d = json.loads(raw)
fmt = next(((ea, ind, fin) for ea in (False, True) for ind in (1, 2, None) for fin in ('', '\n')
            if json.dumps(d, ensure_ascii=ea, indent=ind) + fin == raw), None)
if fmt is None:
    fmt = next(((ea, None, fin, sep) for ea in (False, True) for fin in ('', '\n') for sep in [(',', ':')]
                if json.dumps(d, ensure_ascii=ea, separators=sep) + fin == raw), None)
if fmt is None:
    raise SystemExit('format non reproductible, je n ecris rien')
T = d['taux']
# indice dans d['offres'] : (début du titre, prix, devise)
P = {
    181: ('Kombiangebot', 685, 'EUR'), 228: ('Patente Nautica', 1100, 'EUR'),
    323: ('Ship Security', 165, 'GBP'), 334: ('RYA Coastal Skipper', 520, 'GBP'),
    377: ('Intro to Sailing', 1995, 'USD'), 378: ('Beginner Sailing', 4190, 'USD'),
    379: ('The Advanced Week', 4480, 'USD'), 380: ('Monohull', 3980, 'USD'),
    382: ('Girls Only', 4190, 'USD'), 383: ('Luxury', 8925, 'USD'), 385: ('exVirgins', 2995, 'USD'),
    877: ('Vitorlás alaptanfolyam', 225000, 'HUF'), 879: ('Kiscsoportos', 65000, 'HUF'),
    878: ('Vitorlás + motorcsónak', 285000, 'HUF'), 381: ('Book Your', 3790, 'USD'),
    882: ('Vitorlás + kisgéphajó', 285000, 'HUF'), 888: ('Curs intensiv', 1200, 'RON'),
    892: ('Sailcamp', 2450, 'RON'), 893: ('Sailing 5 zile', 6750, 'RON'),
}
n = 0
for i, (titre, prix, dev) in P.items():
    o = d['offres'][i]
    if not o['titre'].startswith(titre):
        print('ignorée (titre différent)', i, o['titre'])
        continue
    if o.get('prix_eur'):
        continue
    eur = prix / T[dev] if dev in ('HUF', 'RON') else prix * T[dev]
    o.update(prix=prix, devise=dev, prix_eur=round(eur), prix_publie=True, verifie='2026-12-02')
    n += 1
ea, ind, fin = fmt[:3]
kw = {'separators': fmt[3]} if len(fmt) > 3 else {}
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=ea, indent=ind, **kw) + fin)
print(n, 'prix posés')
