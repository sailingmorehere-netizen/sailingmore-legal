import json, re, collections, os
os.chdir('/opt/data/cache/claude-nuit/travail/projets/sailingmore')
d = json.load(open('stages.json'))
o = d['offres']
a = [x for x in o if not x.get('hors_offre')]
print(len(o), len(a))
for k in ('prix_eur', 'debut', 'fin', 'niveau', 'duree_jours', 'lieu'):
    print(k, sum(1 for x in a if x.get(k) in (None, '')))
for k in ('niveau', 'duree_jours'):
    v = [x for x in a if x.get(k) in (None, '')]
    print('---', k, collections.Counter(x['ecole'] for x in v).most_common(15))
print('niveaux', collections.Counter(x.get('niveau') for x in a))
print('--- sans duree: titres')
for x in a:
    if not x.get('duree_jours'):
        t = x['titre']
        if re.search(r'(?i)\d\s*-?\s*(day|jour|tag|dag|día|dia|giorn|week|woche|semaine|nuit|night|h\b|hour|heure|stunde|uur)|week-?end|weekend|journée|full day|half|soirée|evening|avond|(zwei|drei|two|three|five|one)\b', t):
            print(x['ecole'][:20], '|', t, '|', x.get('lien'))
r = json.load(open('regates.json'))
print(type(r), list(r)[:20] if isinstance(r, dict) else len(r))
rr = r if isinstance(r, list) else next(v for v in r.values() if isinstance(v, list) and len(v) > 1000)
print(len(rr))
print(json.dumps(rr[:3], ensure_ascii=False))
nv = [x for x in rr if x.get('niveau')]
print(len(nv), collections.Counter(x['niveau'] for x in nv))
for x in nv[:8]:
    print(json.dumps(x, ensure_ascii=False))
c = collections.Counter(k for x in rr for k, v in x.items() if v not in (None, '', []))
print(c)
for k in ('type', 'source', 'serie', 'categorie', 'portee'):
    print(k, collections.Counter(str(x.get(k)) for x in rr).most_common(15))
