#!/usr/bin/env python3
"""Tâche 9 : extraits datés (futur) des offres sans debut, depuis le cache de _sonde_debut9."""
import json, re
from urllib.parse import urlparse
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
c = json.load(open('cache_debut9.json'))
MOIS = r'(?:jan|feb|f[ée]v|m[aä]r|apr|avr|abr|ma[iyj]|mei|mag|ju[nil]|giu|lug|aug|ao[ûu]|se[pt]|set|o[ck]t|ott|nov|d[eé][cz]|dic|gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre)[a-zäéûç.]*'
RX = re.compile(r'(?:\b\d{1,2}[./]\s?\d{1,2}[./]\s?(?:2027|27\b)|\b\d{1,2}(?:\.|er|st|nd|rd|th)?\s+%s\s+2027|\b%s\s+\d{1,2},?\s+2027|2027-\d\d-\d\d|\b\d{1,2}[./]12[./]2026|\b\d{1,2}\s+(?:dicembre|décembre|December|Dezember)\s+2026)' % (MOIS, MOIS), re.I)
vu = {}
for e in d['offres']:
    if e.get('debut') or e.get('hors_offre'):
        continue
    t = c.get(e['lien'], '')
    h = list(RX.finditer(t))
    if h:
        vu.setdefault(e['lien'], (h, []))[1].append(e['titre'])
for u, (h, ts) in vu.items():
    print('\n##', u, '|', ' / '.join(x[:50] for x in ts))
    fin = 0; n = 0
    for x in h:
        if x.start() < fin: continue
        fin = x.end() + 70; n += 1
        print('  «', c[u][max(0, x.start()-110):fin], '»')
        if n == 4: break
print(len(vu), 'pages,', sum(len(v[1]) for v in vu.values()), 'offres')
