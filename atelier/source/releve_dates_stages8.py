#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 11 (01/12/2026) : ultra-sailing.hr publie, sur chaque page de cours, une liste « From dd.mm.yyyy. until dd.mm.yyyy. »
suivie de « Finished » ou non. On prend la première session à venir (non terminée, postérieure à aujourd'hui) ;
fin = date « until » de la même session. Rien n'est écrit si la page n'en publie aucune.
Usage : releve_dates_stages8.py [--ecrit]   (puis deduit_duree_jours.py)"""
import json, re, sys, html, datetime, urllib.request

F = 'projets/sailingmore/stages.json'
AUJ = datetime.date(2026, 12, 1)
RX = re.compile(r'From (\d\d)\.(\d\d)\.(\d{4})\. until (\d\d)\.(\d\d)\.(\d{4})\.\s*([^F]{0,40})')


def texte(url):
    h = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
    h = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))


d = json.load(open(F, encoding='utf-8'))
n = 0
for e in d['offres']:
    if e.get('ecole_slug') != 'ultra' or e.get('debut') or e.get('hors_offre'):
        continue
    try:
        t = texte(e['lien'])
    except Exception as x:
        print('ERREUR', e['lien'], x); continue
    best = None
    for m in RX.finditer(t):
        a = datetime.date(int(m[3]), int(m[2]), int(m[1]))
        b = datetime.date(int(m[6]), int(m[5]), int(m[4]))
        if a > AUJ and not m[7].strip().startswith('Finished') and (best is None or a < best[0]):
            best = (a, b)
    if not best:
        print('aucune session à venir', e['lien']); continue
    e['debut'] = best[0].isoformat()
    e['fin'] = best[1].isoformat()
    n += 1
    print(e['titre'][:45], e['debut'], e['fin'])
if '--ecrit' in sys.argv and n:
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'offres datées ;', sum(1 for e in d['offres'] if not e.get('debut')), 'sans debut /', len(d['offres']))
