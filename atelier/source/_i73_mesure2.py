import json, collections, datetime as dt
o = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
act = [x for x in o if not x.get('hors_offre') and not x.get('info')]
both = [x for x in act if x.get('debut') and x.get('fin') and x.get('duree_jours')]
c = collections.Counter()
for x in both:
    n = (dt.date.fromisoformat(x['fin'][:10]) - dt.date.fromisoformat(x['debut'][:10])).days + 1
    c['egal' if n == x['duree_jours'] else 'different'] += 1
print('debut+fin+duree', len(both), c)
s = [x for x in act if x.get('debut') and x.get('duree_jours') and not x.get('fin')]
print('debut+duree sans fin', len(s), collections.Counter(x['duree_jours'] for x in s).most_common(12))
print('debut+fin sans duree', sum(1 for x in act if x.get('debut') and x.get('fin') and not x.get('duree_jours')))
for x in [x for x in s if x['duree_jours'] == 1][:8]:
    print(x['ecole'], '|', x['titre'], x['debut'], x.get('duree_src'), x.get('duree_texte'), x['lien'])
print('--- duree_texte, sans duree')
for x in act:
    if x.get('duree_texte') and not x.get('duree_jours'):
        print(x['ecole'], '|', x['duree_texte'], '|', x.get('source'), x.get('controle'))
print([x for x in act if x.get('duree_texte') and x.get('duree_jours')][:3])
