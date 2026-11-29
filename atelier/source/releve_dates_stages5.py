#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 37 : relève debut/fin pour les pages dont le calendrier met l'ANNÉE AVANT les jours :
  lagoo.ch   « 2027 März: 26. - 29. März (Fr-Mo...) »
  zeilschoolup « 2027 Zomerweek 28 (11 juli t/m 14 juli) »
Décision : PROCHAINE session écrite (début >= aujourd'hui, durée 0..30 j), année lue sur la page, jamais devinée.
Usage : releve_dates_stages5.py [--ecrit]   (puis deduit_duree_jours.py)"""
import json, re, sys, html, datetime as dt, urllib.request, collections
F = 'projets/sailingmore/stages.json'
AUJ = dt.date(2026, 11, 29)
MOIS = {}
for i, ns in enumerate(['januar januari', 'februar februari', 'märz maart', 'april', 'mai mei', 'juni',
                        'juli', 'august augustus', 'september', 'oktober', 'november', 'dezember december'], 1):
    for n in ns.split(): MOIS[n] = i
M = '|'.join(MOIS)
# lagoo : 2027 März: 26. - 29. März   |  2027 April: 15. - 18. April
R_L = re.compile(r'(20\d\d)\s+(' + M + r'):\s*(\d{1,2})\.\s*-\s*(\d{1,2})\.\s*(' + M + r')\b', re.I)
# zeilschoolup : 2027 Zomerweek 28 (11 juli t/m 14 juli)  |  2027 Meivakantie (25 april t/m 30 april)
R_Z = re.compile(r'(20\d\d)\s+[A-Za-z]+(?:\s+\d+)?\s*\((\d{1,2})\s+(' + M + r')\s+t/m\s+(\d{1,2})\s+(' + M + r')\)', re.I)

def D(a, m, j):
    try: return dt.date(int(a), MOIS[m.lower()], int(j))
    except (ValueError, KeyError): return None

def periodes(t):
    out = set()
    for a, m1, j1, j2, m2 in R_L.findall(t):
        out.add((D(a, m1, j1), D(a, m2, j2)))
    for a, j1, m1, j2, m2 in R_Z.findall(t):
        out.add((D(a, m1, j1), D(a, m2, j2)))
    return sorted(p for p in out if p[0] and p[1] and p[0] >= AUJ and 0 <= (p[1] - p[0]).days <= 30)

def texte(url):
    r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    t = urllib.request.urlopen(r, timeout=20).read().decode('utf8', 'ignore')
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))

d = json.load(open(F))
offres = d['offres']
liens = collections.Counter(e['lien'] for e in offres)
n = 0
for e in offres:
    if e.get('debut') or e.get('hors_offre') or e['ecole_slug'] not in ('lagoo', 'zeilschoolup'):
        continue
    if liens[e['lien']] > 1: continue
    try: p = periodes(texte(e['lien']))
    except Exception as x:
        print('ERR', e['lien'], x); continue
    if not p: print('aucune', e['titre'][:50]); continue
    n += 1
    print(e['ecole_slug'], e['titre'][:45], p[0][0], p[0][1])
    if '--ecrit' in sys.argv:
        e['debut'], e['fin'] = p[0][0].isoformat(), p[0][1].isoformat()
if '--ecrit' in sys.argv and n:
    json.dump(d, open(F, 'w'), ensure_ascii=False, indent=1)
print(n, 'offres datées')
