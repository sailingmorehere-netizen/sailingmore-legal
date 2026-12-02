import json, collections, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'stages.json')
L = json.load(open(P, encoding='utf-8'))['offres']
v = [e for e in L if e.get('duree_jours') in (None, '', [])]
print(len(v), sum(1 for e in v if e.get('hors_offre')), sum(1 for e in v if e.get('duree_texte')))
c = collections.Counter(e['ecole'] for e in v)
for k, n in c.most_common(14):
    ex = [e for e in v if e['ecole'] == k][:2]
    print(n, k, [(e['titre'][:50], e.get('duree_texte'), e['lien'][-50:]) for e in ex])
