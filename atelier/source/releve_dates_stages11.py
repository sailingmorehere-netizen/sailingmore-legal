#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 17 (04/12/2026) : Sailway Algarve, prochaine sortie écrite sur la page. Début seul (aucune fin écrite).
Usage : releve_dates_stages11.py [--ecrit]"""
import collections, html, json, re, shutil, sys, urllib.request

F = 'projets/sailingmore/stages.json'
LIEN = 'https://sailway.es/producto/travesia-velero-algarve-ria-formosa/'
h = urllib.request.urlopen(urllib.request.Request(LIEN, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
d = json.load(open(F, encoding='utf-8'))
c = [e for e in d['offres'] if e['lien'] == LIEN and not e.get('debut') and not e.get('hors_offre')]
if not re.search(r'Próxima salida: ?02/07/2027', t):
    print('mention absente : rien écrit')
    c = []
if len(c) == 1:
    c[0]['debut'] = '2027-07-02'
    if '--ecrit' in sys.argv:
        shutil.copy(F, F + '.bak-avant-reprise17')
        json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sans = [e for e in d['offres'] if not e.get('debut')]
print(len(c), 'offre datée ;', len(sans), 'sans debut, dont hors_offre :', sum(1 for e in sans if e.get('hors_offre')))
# pages refusées au dernier balayage (cache/t17dates_sonde.py)
try:
    p = json.load(open('cache/t17dates_pages.json'))
    n = collections.Counter(p[e['lien']][1] for e in sans if e.get('lien') in p and p[e['lien']][0] is None)
    print('offres dont la page ne se lit pas :', sum(n.values()), dict(n))
except OSError:
    pass
