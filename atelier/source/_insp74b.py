import json, os, collections
os.chdir('/opt/data/cache/claude-nuit/travail/projets/sailingmore')
d = json.load(open('stages.json'))
a = [x for x in d['offres'] if not x.get('hors_offre')]
print(collections.Counter(k for x in a for k in x if k.endswith('_src')))
print('--- SANS NIVEAU')
for i, x in enumerate(a):
    if not x.get('niveau'):
        print(x['ecole'][:14], '|', x['titre'][:95], '|', x.get('type'), '|', x.get('lien', '')[8:110])
