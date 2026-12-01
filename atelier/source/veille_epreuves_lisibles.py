# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Compte les épreuves au classement lisible (champ « resultats » non vide dans regates.json)
et écrit projets/sailingmore/1-direction/veille-epreuves-lisibles.json (date, lisibles, total)."""
import json, datetime
SRC = 'projets/sailingmore/regates.json'
OUT = 'projets/sailingmore/1-direction/veille-epreuves-lisibles.json'
d = json.load(open(SRC, encoding='utf-8'))
L = d['regates']
lisibles = sum(1 for e in L if (e.get('resultats') or '').strip())
m2s = sum(1 for e in L if (e.get('resultats') or '').strip() and 'manage2sail' in e['resultats'])
today = datetime.date.today().isoformat()
out = {'date': today, 'lisibles': lisibles, 'total': len(L), 'dont_manage2sail': m2s,
       'seuil': 200, 'rouvrir_question': lisibles >= 200,
       'regle': 'epreuve lisible = champ resultats non vide dans regates.json'}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(out)
