import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verifie_cotes_bateaux as v
d = json.load(open(v.RACINE / 'projets/sailingmore/site/bateaux-fiches.json'))
for b in d.get('bateaux', []):
    if b['slug'] in v.CORRESPONDANCE.values():
        print({k: b.get(k) for k in ('slug', 'loa_m', 'draft_min_m', 'draft_max_m')})
for k, o in v.charger_bateaux().items():
    print(k, v.mesurer(o))
