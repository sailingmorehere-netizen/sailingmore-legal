#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 9 (02/12/2026) : calendriers publiés des écoles. Première session À VENIR, jamais déduite.
BH Marine : sessions publiées dans la page (BHPpublishedDates), rattachées au cours par serviceId/bookingUrl.
Autres : ligne lue à la main, écrite seulement si la mention est toujours sur la page.
Usage : releve_dates_stages9.py [--ecrit]   (puis deduit_duree_jours.py)"""
import json, re, sys, html, urllib.request
from datetime import date

F = 'projets/sailingmore/stages.json'
AUJ = date.today().isoformat()
BH = 'https://www.bhmarine.co.uk'
SK = 'https://www.skipper-academy.ro/lista-de-preturi/'
SKC = 'https://www.skipper-academy.ro/calendar-cursuri/'
W = 'https://www.segelschule-weber.de/'
# (lien, titre exact ou None, debut, fin, page source si différente, mention à retrouver dans le texte)
T = [
 (SK, 'Curs Sailing Inițial (Limanu)', '2027-03-27', '2027-03-28', SKC, r'Calendar 2027 .*Curs Sailing Inițial 2 zile 27-28 Martie la Limanu'),
 (SK, 'Sailcamp (3 zile, Limanu)', '2027-03-29', '2027-03-31', SKC, r'Calendar 2027 .*Sailcamp de 3 zile 29-31 Martie'),
 (SK, 'Curs motor CD (3 zile)', '2027-02-27', '2027-03-01', SKC, r'Calendar 2027 .*Curs Motor CD Snagov 27 Feb . 01 Mar'),
 ('https://lazyjack.hu/vitorlas-tanfolyam/', None, '2027-04-09', '2027-04-11', None, r'Gyakorlati tanfolyam 2027\. április 9-10-11\.'),
 (W + 'Jugendsegelkurs', None, '2027-07-05', '2027-07-16', None, r'1\. Kurs 05\.07\. - 16\.07\.2027'),
 # cours du soir hebdomadaire : début seul
 (W + 'Segelkurs-See-SSS', None, '2027-11-02', None, None, r'jeweils dienstags ab 02\.11\.2027'),
]
CACHE = {}


def brut(url):
    if url not in CACHE:
        CACHE[url] = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
    return CACHE[url]


def texte(url):
    h = brut(url)
    # les cases à cocher de Weber portent la session dans un <span> : gardé par le retrait des balises
    h = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))


def bhmarine(url):
    """(debut, fin) de la prochaine session du cours dont bookingUrl = ce lien ; None sinon."""
    h = brut(url)
    chemin = url[len(BH):]
    ids = set()
    for m in re.finditer(r'\\?"serviceId\\?":\\?"([0-9a-f-]{36})\\?",\\?"bookingUrl\\?":\\?"((?:\\+/|[^"\\])+)', h):
        if re.sub(r'\\+/', '/', m.group(2)) == chemin:
            ids.add(m.group(1))
    if len(ids) != 1:
        return None, 'serviceId introuvable (%d)' % len(ids)
    i = ids.pop()
    bloc = re.search(r'window\.BHPpublishedDates=(\{.*?\});', h)
    if not bloc:
        return None, 'BHPpublishedDates absent'
    s = bloc.group(1)
    if '\\"' in s:
        s = s.replace('\\"', '"')
    sessions = sorted((a[:10], b[:10]) for a, b in json.loads(s).get(i, []) if a[:10] > AUJ)
    return (sessions[0], i) if sessions else (None, 'aucune session à venir pour ' + i)


d = json.load(open(F, encoding='utf-8'))
n = 0


def pose(e, debut, fin, src):
    global n
    n += 1
    print(e['ecole_slug'], '|', e['titre'][:50], '|', debut, fin or '-', '| durée en base :', e.get('duree_jours'), '|', src)
    e['debut'] = debut
    if fin:
        e['fin'] = fin


for e in d['offres']:
    if e['lien'].startswith(BH + '/booking-calendar/') and not e.get('debut') and not e.get('hors_offre'):
        try:
            s, info = bhmarine(e['lien'])
        except Exception as x:
            print('ERREUR', e['lien'], x); continue
        if not s:
            print('IGNORÉ', e['lien'], info); continue
        # un programme étalé sur des mois n'est pas contigu : la paire publiée est gardée telle quelle
        pose(e, s[0], s[1], info)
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
    if debut <= AUJ:
        print('PASSÉE', lien, debut); continue
    pose(cibles[0], debut, fin, source or lien)
if '--ecrit' in sys.argv and n:
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'offres datées ;', sum(1 for e in d['offres'] if not e.get('debut')), 'sans debut /', len(d['offres']))
