# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 19 : un prix lu le 02/12/2026 sur la page `lien`, manqué par les balayages précédents.
Rehbach /segelkurse : les fiches de cours (avec « Preis: ») sont dans des gabarits HTML de la page,
affichés au clic ; page-catalogue = plus bas prix de cours (265 €, Jüngsten I).
Titre ou école différents -> ignorée. Rejouable."""
import json

F = 'projets/sailingmore/stages.json'
raw = open(F, encoding='utf-8').read()
d = json.loads(raw)
fmt = None
for ea in (False, True):
    for ind in (1, 2, None):
        for fin in ('', '\n'):
            if fmt is None and json.dumps(d, ensure_ascii=ea, indent=ind) + fin == raw:
                fmt = (ea, ind, fin)
if fmt is None:
    raise SystemExit('format non reproductible, je n ecris rien')
o = d['offres'][167]
if o['ecole_slug'] != 'rehbach' or o['lien'] != 'https://segelschule-rehbach.de/segelkurse/':
    raise SystemExit('offre 167 différente, je n ecris rien')
if o.get('prix_eur'):
    raise SystemExit(0)
o.update(prix=265, devise='EUR', prix_eur=265, prix_publie=True, verifie='2026-12-02')
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=fmt[0], indent=fmt[1]) + fmt[2])
print('1 prix posé')
