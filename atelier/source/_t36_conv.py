import json,collections,re
O=json.load(open('projets/sailingmore/stages.json'))['offres']
print(collections.Counter(k for o in O if o.get('hors_offre') for k in o if 'hors' in k or 'motif' in k or 'raison' in k))
for o in [o for o in O if o.get('hors_offre')][-2:]: print(json.dumps(o,ensure_ascii=False))
for o in O:
    if re.search('ligne|online|martinique|le marin|paleros|vounaki|kiato|la rochelle|valenc|troms|estensi',str(o.get('lieu','')),re.I):
        print({k:o.get(k) for k in('ecole','lieu','region','pays','pays_nom','lat','lon','precision','lieu_src')})
