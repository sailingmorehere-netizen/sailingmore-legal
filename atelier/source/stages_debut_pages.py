#!/usr/bin/env python3
"""Tâche 62 : lit (GET seulement) la page `lien` des offres sans debut ; ne retient qu'une plage
de dates EXPLICITE (année écrite) à venir. Jamais de date déduite de la saison.
Offre dont le lien est partagé avec d'autres offres : ignorée (page d'index, ambigu).
Usage : stages_debut_pages.py [--ecrire]"""
import json, os, re, sys, html, urllib.request, collections, datetime as dt
from concurrent.futures import ThreadPoolExecutor

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'stages.json')
d = json.load(open(P, encoding='utf-8'))
L = d['offres']
AUJ = dt.date(2026, 12, 2)
M = {}
for i, noms in enumerate([
    'january janvier januar gennaio enero janeiro januari jan',
    'february février fevrier februar febbraio febrero fevereiro februari feb',
    'march mars märz maerz marzo março marco maart mar',
    'april avril aprile abril apr',
    'may mai maggio mayo maio mei',
    'june juin juni giugno junio junho jun',
    'july juillet juli luglio julio julho jul',
    'august août aout agosto ago augustus aug',
    'september septembre settembre septiembre setembro sep sept',
    'october octobre oktober ottobre octubre outubro oktober oct okt',
    'november novembre novembro nov',
    'december décembre decembre dezember dicembre diciembre dezembro dec dez']):
    for n in noms.split():
        M[n] = i + 1
MOIS = '|'.join(sorted(M, key=len, reverse=True))
J = r'(\d{1,2})(?:st|nd|rd|th|er|\.)?'
SEP = r'\s*(?:-|–|—|to|au|bis|al|a|tot|until)\s*'
# 5-12 July 2027 / 5. - 12. Juli 2027
R1 = re.compile(rf'\b{J}{SEP}{J}\s+({MOIS})\.?,?\s+(20\d\d)\b', re.I)
# 28 June - 5 July 2027
R2 = re.compile(rf'\b{J}\s+({MOIS})\.?{SEP}{J}\s+({MOIS})\.?,?\s+(20\d\d)\b', re.I)
# 12/07/2027 - 19/07/2027, 12.07.2027 - 19.07.2027
R3 = re.compile(rf'\b(\d{{1,2}})[/.](\d{{1,2}})[/.](20\d\d)\.?{SEP}(\d{{1,2}})[/.](\d{{1,2}})[/.](20\d\d)\b')
# 2027-07-12 - 2027-07-19 ou 2027-07-12 / 2027-07-19
R4 = re.compile(r'\b(20\d\d)-(\d\d)-(\d\d)\s*(?:-|–|—|/|to|au)\s*(20\d\d)-(\d\d)-(\d\d)\b')


def lire(u):
    try:
        r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        t = urllib.request.urlopen(r, timeout=20).read().decode('utf-8', 'ignore')
    except Exception:
        return ''
    t = re.sub(r'(?s)<(script|style|nav|footer|header)\b.*?</\1>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))


def mk(y, m, dd):
    try:
        return dt.date(int(y), int(m), int(dd))
    except ValueError:
        return None


def plages(t):
    out = []
    for a, b, mo, y in R1.findall(t):
        m = M[mo.lower()]
        out.append((mk(y, m, a), mk(y, m, b)))
    for a, m1, b, m2, y in R2.findall(t):
        m1, m2 = M[m1.lower()], M[m2.lower()]
        y1 = int(y) - (1 if m1 > m2 else 0)
        out.append((mk(y1, m1, a), mk(y, m2, b)))
    for a, m1, y1, b, m2, y2 in R3.findall(t):
        out.append((mk(y1, m1, a), mk(y2, m2, b)))
    for y1, m1, a, y2, m2, b in R4.findall(t):
        out.append((mk(y1, m1, a), mk(y2, m2, b)))
    return sorted({(a, b) for a, b in out if a and b and a >= AUJ and 0 <= (b - a).days <= 29})


vide = [e for e in L if not e.get('debut') and not e.get('hors_offre') and not e.get('debut_ecarte')]
partage = collections.Counter(e['lien'] for e in L)
cible = [e for e in vide if partage[e['lien']] == 1]
liens = sorted({e['lien'] for e in cible})
with ThreadPoolExecutor(16) as ex:
    pages = dict(zip(liens, ex.map(lire, liens)))
if '--diag' in sys.argv:
    k = 0
    for e in cible:
        t = pages.get(e['lien'], '')
        m = re.search(r'.{50}\b(?:2026|2027)\b.{50}', t)
        if m and not plages(t):
            k += 1
            if k <= 40:
                print(e['lien'][:70], '|', m.group(0))
    print('pages avec année sans plage reconnue:', k)
n = 0
for e in cible:
    pl = plages(pages.get(e['lien'], ''))
    if not pl:
        continue
    a, b = pl[0]  # prochaine session datée
    n += 1
    print(a, b, '|', e['ecole'][:16], '|', e['titre'][:50])
    if '--ecrire' in sys.argv:
        e['debut'], e['fin'] = a.isoformat(), b.isoformat()
        e['duree_jours'] = (b - a).days + 1
        e['debut_src'] = 'page'
print('remplis:', n, '/ sans debut:', len(vide), '/ liens non partagés:', len(cible))
if '--ecrire' in sys.argv:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
