# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Prix Reichenau relus le 30/11/2026 sur https://segelschule-insel-reichenau.de/preise/ (liée depuis
chaque `lien`) : prix régulier TTC, remise 5 % conditionnelle exclue. Offres repérées par leur lien,
seules les valeurs vides sont écrites. Rejouable."""
import json

F = 'projets/sailingmore/stages.json'
PRIX = {'/bodenseeschifferpatent-kat-a-motor/': 410, '/bodenseeschifferpatent-kat-d-segel/': 680,
        '/kurse/grundkurs/': 415, '/hochrheinpatent/': 210}

raw = open(F, encoding='utf-8').read()
d = json.loads(raw)
FMT = next(((ea, ind, fin) for ea in (False, True) for ind in (2, 1) for fin in ('', '\n')
            if json.dumps(d, ensure_ascii=ea, indent=ind) + fin == raw), None)
if FMT is None:
    raise SystemExit('format non reproductible, je n ecris rien')
n = 0
for o in d['offres']:
    if o.get('ecole_slug') != 'reichenau' or not o.get('debut') or o.get('prix_eur') is not None:
        continue
    for fin_lien, p in PRIX.items():
        if o['lien'].endswith(fin_lien):
            o.update(prix=p, prix_eur=p, prix_publie=True)
            n += 1
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=FMT[0], indent=FMT[1]) + FMT[2])
print(n, 'prix posés')
