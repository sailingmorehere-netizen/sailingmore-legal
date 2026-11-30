#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 14 : dates lues à la main sur la page de l'offre ou le calendrier de l'école (30/11/2026).
Chaque ligne porte sa source et la mention exacte : rien n'est écrit si la mention n'est plus sur la page.
Sessions à venir seulement ; fin = None quand la page ne la publie pas.
Usage : releve_dates_stages6.py [--ecrit]   (puis deduit_duree_jours.py)"""
import json, re, sys, html, urllib.request

F = 'projets/sailingmore/stages.json'
S = 'https://seafarersailing.co.uk/rya-training-centres/'
R = 'https://www.segelschule-rueckenwind.de/alle-kurse-termine-und-preise/'
C7 = 'https://7seassailing.com/all-courses/'
CAL7 = 'https://7seassailing.com/schedule-new/'
NEMO = 'https://nemosailing.fi/'
# (lien de l'offre, titre exact ou None, debut, fin, page source si différente, mention à retrouver)
T = [
 (S + 'croatia/', None, '2027-05-08', None, None, r'8-May-2027'),
 (S + 'southampton-uk/', None, '2027-03-27', '2027-03-28', None, r'27 - 28 March 2027'),
 (S + 'specialist-courses/big-boat-sailing/', None, '2027-03-06', None, None, r'6th Mar 2027'),
 (S + 'specialist-courses/catamaran-training/', None, '2027-05-16', None, None, r'16 May 2027'),
 ('https://www.soleil-scuola-nautica.it/corsi/corso-navigazione-costiera/', None, '2026-12-05', '2026-12-06', None, r'5-6 dicembre 2026'),
 # sessions en week-ends séparés ou fin de pratique non publiée : pas de fin, sinon deduit_duree_jours.py
 # poserait une durée fausse (l'écart calendaire n'est pas le nombre de jours de cours)
 ('https://www.soleil-scuola-nautica.it/corsi/corso-vela-base/', None, '2027-02-20', None, None, r'20-21 febbraio . 6-7 marzo 2027'),
 (R + 'sportbootfuehrerscheine-binnen/sbf-binnen-motor/', None, '2027-03-13', None, None, r'Kurstermine 2027 .{0,250}?13\./14\.03\.'),
 (R + 'funk/seefunkzeugnis-src/', None, '2027-03-06', '2027-03-07', None, r'SRC März 2027 06\./07\.03\.'),
 (R + 'yachtsegeln/segelschein-yacht/', None, '2027-05-02', '2027-05-07', None, r'2027: .{0,200}?02\.-07\. Mai'),
 ('https://segelschule-grosse-freiheit.de/produkt/kurs-zum-amtlichen-sportseeschifferschein-sss-theorie/', None, '2027-01-09', None, None, r'09\./10\.01\. .30\.01\./31\.01\.2027'),
 (NEMO, 'Johdatus purjehdukseen 4 h (19.5.2027)', '2027-05-19', '2027-05-19', None, r'19\.5\.2027 Johdatus purjehdukseen'),
 (NEMO, 'Yöpurjehduskurssi (14.9.2027)', '2027-09-14', '2027-09-14', None, r'14\.9\.2027 klo 19-23 Yöpurjehduskurssi'),
 (NEMO, 'Purjehdus Porkkalaan 2 pv + Purjehtijakurssin osa 2', '2027-06-19', '2027-06-20', None, r'19\.-20\.6\.2027 Purjehdus Porkkalaan'),
 (NEMO, 'Helsinki–Tallinna Race', '2027-08-20', '2027-08-22', None, r'20\.-22\.8\.2027 Helsinki-Tallinna Race'),
 ('https://www.jadralni-klub.si/tecaji/sola-jadranja/', None, '2027-04-04', None, None, r'Pričetek tečaja 4\. APRIL 2027'),
 ('https://www.ezs.nl/training-deksman.html', None, '2027-03-05', '2027-03-06', None, r'data 2026 en 2027 .{0,120}?5 en 6 maart'),
 ('https://sailway.es/producto/nivel-1-curso-escuela-de-vela/', None, '2026-12-05', None, None, r'Próxima salida: 05/12/2026'),
 ('https://sailway.es/producto/escuela-de-vela-academy/', None, '2026-12-06', None, None, r'Próxima salida: 06/12/2026'),
 ('https://sailway.es/producto/teoria-capitan-de-yate-curso-presencial/', None, '2026-12-03', None, None, r'Próxima salida: 03/12/2026'),
 # 7 Seas : calendrier de l'école « November 2026 – November 2027 », cours nommés semaine par semaine
 (C7 + 'certificated-courses/rya-competent-crew/', None, '2027-01-16', '2027-01-22', CAL7, r'Jan 16 . 22 Day Skipper Competent Crew'),
 (C7 + 'certificated-courses/rya-day-skipper-sail/', None, '2027-01-16', '2027-01-22', CAL7, r'Jan 16 . 22 Day Skipper Competent Crew'),
 (C7 + 'certificated-courses/rya-coastal-skipper-sail/', None, '2027-03-27', '2027-04-02', CAL7, r'Mar 27 . Apr 2 (?:(?!Week ).)*?Coastal Skipper'),
 ('https://7seassailing.com/skillcraft-training/catamaran-training/', None, '2027-04-10', '2027-04-16', CAL7, r'Apr 10 . 16 (?:(?!Week ).)*?Catamaran Training'),
 (C7 + 'rya-powerboat-courses/rya-level-2-powerboat-course/', None, '2027-01-14', '2027-01-15', CAL7, r'Jan 14 . 15 Powerboat Level 2'),
 (C7 + 'rya-motor-cruising/rya-helmsman-course/', None, '2027-01-16', '2027-01-19', CAL7, r'Jan 16 . 19 RYA Day Skipper Motor RYA Helmsman'),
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
