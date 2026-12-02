#!/usr/bin/env python3
"""Tâche 9 : sonde les pages des offres sans debut ; compte les dates futures lisibles et les met en cache."""
import json, re, html, sys, os, urllib.request, concurrent.futures as cf
from urllib.parse import urlparse

d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
m = [e for e in d['offres'] if not e.get('debut') and not e.get('hors_offre')]
C = 'cache_debut9.json'
cache = json.load(open(C)) if os.path.exists(C) else {}


def lit(url):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20)
        h = r.read(3000000).decode('utf8', 'replace')
        h = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
        return url, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
    except Exception as x:
        return url, 'ERREUR %s' % x


urls = sorted({e['lien'] for e in m} - set(cache))
with cf.ThreadPoolExecutor(8) as p:
    for u, t in p.map(lit, urls):
        cache[u] = t
json.dump(cache, open(C, 'w'))

MOIS = (r'(?:jan|feb|f[ée]v|mar|m[äa]r|apr|avr|abr|may|mai|maj|mei|mag|jun|jui|giu|jul|lug|aug|ao[ûu]|ago|sep|set|oct|okt|ott|nov|dec|d[ée]c|dez|dic|'
        r'enero|marzo|abril|mayo|toukok|kes[äa]k|hein[äa]k|elok|syysk|április|május|június|július|augusztus|szept)[a-zäéûç.]*')
RX = re.compile(r'(?:\b\d{1,2}[./-]\s?\d{1,2}[./-]\s?202[67]\b|\b\d{1,2}(?:st|nd|rd|th|\.|er)?\s+%s\s+202[67]\b|\b%s\s+\d{1,2}(?:st|nd|rd|th)?,?\s+202[67]\b|\b202[67]-\d\d-\d\d\b|\b202[67]\.\s?\d\d\.\s?\d\d)' % (MOIS, MOIS), re.I)


def futur(s):
    return '2027' in s or re.search(r'(?:12[./-]\s?2026|dec|déc|dez|dic)', s, re.I)


par = {}
for e in m:
    t = cache[e['lien']]
    h = [x for x in RX.finditer(t) if futur(x.group())]
    par.setdefault(urlparse(e['lien']).netloc, []).append((e, h, t))
print(len(m), 'offres sans debut hors hors_offre ;', sum(t.startswith('ERREUR') for v in par.values() for _, _, t in v), 'en erreur')
for k, v in sorted(par.items(), key=lambda x: -sum(bool(h) for _, h, _ in x[1])):
    a = [(e, h, t) for e, h, t in v if h]
    if a:
        print('%s : %d/%d offres avec date future' % (k, len(a), len(v)))
