#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 38 (02/12/2026) : Slowlife, premier départ hauturier publié. Début seul (aucune date de fin écrite).
Usage : releve_dates_stages10.py [--ecrit]"""
import html, json, re, shutil, sys, urllib.request

F = 'projets/sailingmore/stages.json'
LIEN = 'https://ecoledecroisiereslowlife.com/stage-voile-hauturier'
h = urllib.request.urlopen(urllib.request.Request(LIEN, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
if not re.search(r'Mars 2027 Stage 10 jours // Guadeloupe => Bonaire Départ Dim 13/03', t):
    sys.exit('mention absente : rien écrit')
d = json.load(open(F, encoding='utf-8'))
c = [e for e in d['offres'] if e['lien'] == LIEN and not e.get('debut') and not e.get('hors_offre')]
if len(c) == 1:
    c[0]['debut'] = '2027-03-13'
    if '--ecrit' in sys.argv:
        shutil.copy(F, F + '.bak-avant-reprise38')
        json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sans = [e for e in d['offres'] if not e.get('debut')]
print(len(c), 'offre datée ;', len(sans), 'sans debut, dont hors_offre :', sum(1 for e in sans if e.get('hors_offre')))
