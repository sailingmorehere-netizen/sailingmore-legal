# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 16 (04/12/2026) : Pro-yacht « A+B+C (plachetnice) », 590 € lus sur la page `lien`
(écarté par la tâche 13 pour une 404 depuis corrigée). Timbres (32 € + 10 €) non compris. Rejouable."""
import json

F = 'projets/sailingmore/stages.json'
LIEN = 'https://proyacht.sk/?pagename=kapitanske-kurzy/vodca-maleho-plavidla'
TITRE = 'Kurz Vodca malého plavidla A+B+C (plachetnice)'

raw = open(F, encoding='utf-8').read()
d = json.loads(raw)
FMT = next(((ea, ind, fin) for ea in (False, True) for ind in (2, 1, 0, None) for fin in ('', '\n')
            if json.dumps(d, ensure_ascii=ea, indent=ind) + fin == raw), None)
if FMT is None:
    raise SystemExit('format non reproductible, je n ecris rien')
n = 0
for o in d['offres']:
    if o.get('lien') == LIEN and o.get('titre') == TITRE and not o.get('prix_eur'):
        o.update(prix=590.0, devise='EUR', prix_eur=590, prix_releve=590.0, prix_releve_eur=590,
                 prix_publie=True, controle='oui', verifie='2026-12-04')
        n += 1
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=FMT[0], indent=FMT[1]) + FMT[2])
print(n, 'prix posé')
