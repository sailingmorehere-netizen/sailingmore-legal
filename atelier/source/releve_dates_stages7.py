#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 14, suite (30/11/2026) : calendriers publiés des écoles, lus à la main.
Chaque ligne porte sa source et la mention exacte : rien n'est écrit si la mention n'est plus sur la page.
Sessions à venir seulement (la première) ; fin = None quand la page ne la publie pas sans ambiguïté.
Usage : releve_dates_stages7.py [--ecrit]   (puis deduit_duree_jours.py)"""
import json, re, sys, html, urllib.request

F = 'projets/sailingmore/stages.json'
OD = 'https://solajadranja.si/tecaji/'
ODT = 'https://solajadranja.si/termini/'
IN = 'https://in2theblue.com/regatta-inshore-offshore-training/'
U = 'https://www.unitysailing.com/'
S7 = 'https://7seassailing.com/'
CAL7 = S7 + 'schedule-new/'
# (lien de l'offre, titre exact ou None, debut, fin, page source si différente, mention à retrouver)
T = [
 (OD, 'Tečaj jadranja – 1 dan', '2027-04-18', '2027-04-18', ODT, r'18\. 04\. 2027 Tečaj jadranja 139'),
 (OD, 'Tečaj jadranja – 2 dni', '2027-05-08', '2027-05-09', ODT, r'08\. 05\. . 09\. 05\. 2027 Tečaj jadranja . 2 dni'),
 (OD, 'Tečaj pristajanja', '2027-04-11', None, ODT, r'11\. 04\. 2027 Tečaj pristajanja'),
 (OD, 'Tečaj skiper – jadrnica', '2027-04-03', None, ODT, r'03\. 04\. . 06\. 04\. 2027 Tečaj skiper \d'),
 (OD, 'Individualni navtični tečaj', '2027-03-21', None, ODT, r'21\. 03\. 2027 Individualni tečaj'),
 (IN, 'Regatta Inshore Training, Einzelplatz', '2027-03-12', '2027-03-14', None, r'Inshore . 12\. . 14\.03\.2027'),
 (IN, 'Regatta Offshore Training mit Nachtfahrt, Einzelplatz', '2027-03-30', '2027-04-02', None, r'Offshore . 30\.03\. . 02\.04\.2027'),
 ('https://in2theblue.com/herizon-women-sail-race-academy/', None, '2027-05-15', '2027-05-22', None, r'Erster Event 2027 >> 15\. . 22\. Mai 2027'),
 ('https://stickl.com/en/sportprogramm/segeln-gardasee/segel-trainingszentrum/', None, '2027-04-01', '2027-04-04', None, r'TERMINE 2027: 01\.04\. . 04\.04\. 2027'),
 # dates non consécutives (1,3 jour réparti, série de samedis) : début seul
 (U + 'events/2-days-dh-training', None, '2027-03-11', None, None, r'Dates 11 Mar 2027 . 8 May 2027'),
 (U + 'events/training-series-racing', None, '2027-03-06', None, None, r'Next: Sat, 6 Mar 2027'),
 (U, 'Spinnakers, Foredeck & Pit Training (race crew)', '2027-06-30', None, U + 'events/2-days-dh-training', r'Spinnakers, Foredeck & Pit Training 30 June 2027'),
 ('https://hotchillilode.sk/kapitansky-kurz-preukaz/vodca-maleho-plavidla/', None, '2027-03-12', '2027-03-13', None, r'Termíny kurzov 1\. 12\. . 13\. 03\. 2027'),
 ('https://www.laboratorionautico.it/corso-regata-2026-2027/', 'Corso regata 2026/2027 : un allenamento e una regata', '2026-12-05', None, None, r'05-06 DICEMBRE 2026'),
 # première des départs de la flottille, année en en-tête « data 2027 »
 ('https://tiptopsailing.nl/zeilvakanties/kroatie/', None, '2027-07-10', None, None, r'data 2027 .{0,250}?Sukosan Sukosan 10-07'),
 # 7 Seas, calendrier « November 2026 – November 2027 » : plage publiée différente de la durée de l'offre
 (S7 + 'skillcraft-training/classic-mile-building/', None, '2027-03-27', None, CAL7, r'Mar 27 . Apr 2 (?:(?!Week ).)*?Mile Builder'),
 (S7 + 'all-courses/rya-motor-cruising/rya-day-skipper-motor/', None, '2027-01-16', None, CAL7, r'Jan 16 . 19 RYA Day Skipper Motor'),
]
CACHE = {}


def texte(url):
    if url not in CACHE:
        h = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
        h = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
        CACHE[url] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
    return CACHE[url]


d = json.load(open(F, encoding='utf-8'))
n = 0
for lien, titre, debut, fin, source, mention in T:
    cibles = [e for e in d['offres'] if e['lien'] == lien and (titre is None or e['titre'] == titre)
              and not e.get('debut') and not e.get('hors_offre')]
    if len(cibles) != 1:
        print('IGNORÉ (offres trouvées : %d)' % len(cibles), lien, titre or ''); continue
    try:
        ok = re.search(mention, texte(source or lien))
    except Exception as x:
        print('ERREUR', lien, x); continue
    if not ok:
        print('MENTION ABSENTE', lien, mention); continue
    e = cibles[0]
    n += 1
    print(e['ecole_slug'], '|', e['titre'][:50], '|', debut, fin or '-', '| durée en base :', e.get('duree_jours'))
    e['debut'] = debut
    if fin:
        e['fin'] = fin
if '--ecrit' in sys.argv and n:
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'offres datées ;', sum(1 for e in d['offres'] if not e.get('debut')), 'sans debut /', len(d['offres']))
