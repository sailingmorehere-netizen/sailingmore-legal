#!/usr/bin/env python3
"""Tâche 9 : pour chaque gros domaine, 2 pages brutes : données structurées, liens calendrier, extraits datés."""
import json, re, sys, html, urllib.request
from urllib.parse import urlparse, urljoin

d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
m = [e for e in d['offres'] if not e.get('debut') and not e.get('hors_offre')]


def brut(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20)
    return r.read(3000000).decode('utf8', 'replace')


for dom in sys.argv[1:]:
    v = [e for e in m if urlparse(e['lien']).netloc == dom]
    print('=====', dom, len(v))
    for e in v:
        print('  -', e['titre'][:60], '|', e['lien'], '|', e.get('duree_jours'))
    for e in v[:2]:
        try:
            h = brut(e['lien'])
        except Exception as x:
            print('ERR', x); continue
        print('--', e['lien'], len(h))
        print('  startDate:', re.findall(r'"?startDate"?\s*[:=]\s*"?([^",<]{6,30})', h)[:6])
        L = {urljoin(e['lien'], l) for l in re.findall(r'href="([^"#]+)"', h)
             if re.search(r'calend|schedule|dates|termin|agenda|kalender|booking|book-', l, re.I) and not re.search(r'\.(css|js)', l)}
        print('  liens:', sorted(L)[:12])
        t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
        hits = list(re.finditer(r'202[67]', t))
        for x in [x for x in hits if '©' not in t[x.start()-20:x.start()]][:6]:
            print('   «', t[max(0, x.start()-80):x.end()+50], '»')
