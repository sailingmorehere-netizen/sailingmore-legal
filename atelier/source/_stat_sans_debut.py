import json, collections
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
O = [e for e in d['offres'] if not e.get('debut')]
print(len(O), 'sans debut')
c = collections.Counter(e['ecole_slug'] for e in O)
for s, n in c.most_common(25):
    ex = [e for e in O if e['ecole_slug'] == s]
    print(n, s, len(set(e['lien'] for e in ex)), 'liens;', ex[0]['lien'], '|', ex[0]['titre'][:40], '| hors_offre', sum(1 for e in ex if e.get('hors_offre')))
