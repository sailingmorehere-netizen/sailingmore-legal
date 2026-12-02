#!/usr/bin/env python3
"""Tâche 9 : 2e filet — pages sans date complète mais avec '2027' près d'un mois ou d'un jj.mm ; une fois par domaine/phrase."""
import json, re
from urllib.parse import urlparse
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
c = json.load(open('cache_debut9.json'))
M = re.compile(r'\b(?:january|february|march|april|may|june|july|august|september|october|januar|februar|märz|mai|juni|juli|oktober|janvier|février|mars|avril|juin|juillet|août|enero|marzo|abril|mayo|junio|julio|gennaio|marzo|aprile|maggio|giugno|luglio|maart|mei|augustus|jan|feb|mar|apr|jun|jul|aug|sep|oct)\b|\d{1,2}[./-]\d{1,2}\b', re.I)
vu = set(); pages = {}
for e in d['offres']:
    if not e.get('debut') and not e.get('hors_offre'):
        pages.setdefault(e['lien'], []).append(e['titre'])
n = 0
for u, ts in sorted(pages.items()):
    t = c.get(u, '')
    out = []
    for x in re.finditer(r'2027', t):
        s = t[max(0, x.start()-70):x.end()+60]
        k = re.sub(r'\W', '', t[max(0, x.start()-30):x.end()+20])
        dom = urlparse(u).netloc
        if (dom, k) in vu or not M.search(s):
            continue
        vu.add((dom, k)); out.append(s)
        if len(out) == 3:
            break
    if out:
        n += 1
        print('##', u, '|', ' / '.join(x[:40] for x in ts[:4]))
        for s in out:
            print('  «', s, '»')
print(n)
