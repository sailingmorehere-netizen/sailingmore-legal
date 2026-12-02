#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 21 (02/12/2026) : deux offres Weber dont la page écrit une session 2027.
Usage : releve_dates_stages21.py [--ecrit]"""
import datetime as dt, html, json, re, shutil, sys, urllib.request

F = 'projets/sailingmore/stages.json'
BASE = 'https://www.segelschule-weber.de/'
# page, mention exigée, debut, fin (None : non écrite)
CAS = [('Jugendsegelkurs', r'1\. Kurs 05\.07\. - 16\.07\.2027', '2027-07-05', '2027-07-16'),
       ('Segelkurs-See-SSS', r'dienstags ab 02\.11\.2027', '2027-11-02', None)]
d = json.load(open(F, encoding='utf-8'))
n = 0
for page, mention, debut, fin in CAS:
    h = urllib.request.urlopen(urllib.request.Request(BASE + page, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
    c = [e for e in d['offres'] if e['lien'] == BASE + page and not e.get('debut') and not e.get('hors_offre')]
    if not re.search(mention, t) or len(c) != 1:
        print(page, ': rien écrit')
        continue
    c[0]['debut'] = debut
    if fin:
        c[0]['fin'] = fin
        c[0]['duree_jours'] = (dt.date.fromisoformat(fin) - dt.date.fromisoformat(debut)).days + 1
    n += 1
if n and '--ecrit' in sys.argv:
    shutil.copy(F, F + '.bak-avant-21')
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sans = [e for e in d['offres'] if not e.get('debut')]
print(n, 'offres datées ;', len(sans), 'sans debut, dont hors_offre :', sum(1 for e in sans if e.get('hors_offre')))
