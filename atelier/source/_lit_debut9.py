#!/usr/bin/env python3
"""Tâche 9 : texte d'une page. Usage : _lit_debut9.py <url> [regex] [largeur] [max]"""
import re, sys, html, urllib.request

u = sys.argv[1]
try:
    h = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
except Exception as x:
    sys.exit('ERREUR %s' % x)
if '--brut' not in sys.argv:
    h = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    h = re.sub(r'<[^>]+>', ' ', h)
t = re.sub(r'\s+', ' ', html.unescape(h))
a = [x for x in sys.argv[2:] if x != '--brut']
if not a:
    print(len(t)); print(t[:6000])
else:
    w = int(a[1]) if len(a) > 1 else 100
    n = int(a[2]) if len(a) > 2 else 15
    fin = 0
    for x in re.finditer(a[0], t):
        if x.start() < fin:
            continue
        fin = x.end() + w
        print('«', t[max(0, x.start() - w):fin], '»')
        n -= 1
        if not n:
            break
    print(len(t))
