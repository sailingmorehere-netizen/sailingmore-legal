import json, os, collections
os.chdir('/opt/data/cache/claude-nuit/travail/projets/sailingmore')
d = json.load(open('stages.json'))
a = [x for x in d['offres'] if not x.get('hors_offre')]
v = [x for x in a if not x.get('duree_jours')]
print(len(v), 'avec debut+fin:', sum(1 for x in v if x.get('debut') and x.get('fin')))
for x in sorted(v, key=lambda x: x['ecole']):
    print(x['ecole'][:12], '|', x['titre'][:75], '|', x.get('prix_eur'), '|', x.get('lien', '').split('//')[-1][-60:])
print(collections.Counter(x.get('duree_src') for x in a))
print(collections.Counter(x.get('niveau_src') for x in a))
