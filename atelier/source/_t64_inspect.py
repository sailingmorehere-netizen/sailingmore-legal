import json, collections
from urllib.parse import urlparse
L = json.load(open('projets/sailingmore/stages.json'))['offres']
v = [o for o in L if not o.get('niveau')]
print(collections.Counter(bool(o.get('hors_offre')) for o in v))
for o in v:
    if not o.get('hors_offre'):
        print(urlparse(o['lien']).netloc[:22], '|', o['titre'][:60], '|', o['lien'][-50:])
