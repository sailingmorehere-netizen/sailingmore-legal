import json, re, sys
exec(open('scripts/_i73_releve.py', encoding='utf-8').read().split('urls = sorted')[0].replace("c = [(i, x)", "_c = [(i, x)"))
o = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
for i, mot, n in ((38, '5-day programme', 1), (507, '2-day course', 6), (524, '2-day course', 6), (584, 'Duration 5 days', 3), (585, '5–6 days', 3), (586, 'minimum duration', 2), (178, 'Unterrichtsdauer', 8), (440, '6-8 hours', 4), (490, '1/2 Tag', 3), (858, 'hodiny', 2), (859, 'hodín', 2), (860, 'hodín', 3), (866, 'hétvég', 3), (915, '2', 0)):
    x = o[i]
    t = lire(x['lien']).split('\n')
    print('##', i, x['titre'], '|', x['lieu'], x['pays'], '|', x.get('duree_texte'), x['lien'])
    k = 0
    for j, l in enumerate(t):
        if n and mot.lower() in l.lower():
            print('  ', ' / '.join(t[max(0, j-n//2-1):j+n//2+2])[:600]); k += 1
            if k == 2: break
h = [(x['duree_jours'], x['duree_texte']) for x in o if x.get('duree_jours') == 1 and re.search(r'(?i)hour|heure|\bh\b|tunt|hod|Std|Stunden', x.get('duree_texte') or '')]
print(len(h), h[:6])
