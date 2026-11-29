#!/usr/bin/env python3
"""Lit (GET seulement) la page des offres sans duree_jours, et ne retient qu'une durée EXPLICITE :
un seul nombre de jours trouvé dans le texte visible, ou 'weekend' dans le titre. Ambigu = vide.
Usage : stages_duree_pages.py [--ecrire]"""
import json, os, re, sys, html, urllib.request, collections

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'stages.json')
d = json.load(open(P, encoding='utf-8'))
L = d['offres']
ECOLES = {'Ultra Sailing', 'Sailing Virgins', 'Neilson', 'FüredYacht Oktatóközpont', 'Altura Vela',
          'Tip Top Sailing', 'Zeilschool iSail', 'UKSA', 'Plas Menai', 'Seven Seas School of Yachting'}
JOURS = re.compile(r'(?<![\d.,/€$£-])\b(\d{1,2})[\s-]*(?:days?|day course|jours?|dagen|dag|giorni|nap)\b', re.I)
SEM = re.compile(r'(?<![\d.,/€$£-])\b(one|1|a|een|1)[\s-]*(?:week|weeks|week-long|weekly|hét|hetes)\b', re.I)
WE = re.compile(r'week-?end|weekend', re.I)


def lire(u):
    try:
        r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        t = urllib.request.urlopen(r, timeout=20).read().decode('utf-8', 'ignore')
    except Exception:
        return ''
    t = re.sub(r'(?s)<(script|style|nav|footer|header)\b.*?</\1>', ' ', t)
    return html.unescape(re.sub(r'<[^>]+>', ' ', t))


def explicite(e, page):
    titre = e['titre']
    if re.search(r'soleil-scuola|corso blsd|\(\d ore\)|own boat tuition|corsi derive', e['lien'] + ' ' + titre, re.I) or e['lien'].rstrip('/').endswith('/courses'):
        return None  # nombre sans rapport avec des jours (quiz, heures, index)
    if '/crociere/settimane/' in e['lien']:
        return 7  # rubrique « croisières à la semaine » de l'école
    t = e.get('duree_texte') or ''
    m = re.fullmatch(r'\s*1 h[eé]t\s*', t)
    if m:
        return 7
    m = re.search(r'(\d{1,2})\s*(?:zile|nap|dagen|jours|days|Tage)\b', t, re.I)
    if m and not re.search(r'[×x+]', t):
        return int(m.group(1))
    m = re.search(r'(\d{1,2})[\s-]*(?:day|days|jours|tage?)\b', titre, re.I)
    if m:
        return int(m.group(1))
    m =re.search(r'(\d{1,2})[\s-]*(?:day|days|jours|tage?)\b', titre, re.I)
    if m:
        return int(m.group(1))
    if WE.search(titre) and not re.search(r'\d\s*weekends?|weekends', titre, re.I):
        return 2
    if re.search(r'1 hetes|1 week\b', titre, re.I):
        return 7
    m = re.search(r'(\d{1,2})\s*ddiwrnod', titre, re.I)
    if m:
        return int(m.group(1))
    if re.search(r'\btwee\s?weeks?e?\b', titre, re.I):
        return 14
    if re.search(r'\bweek\b', titre, re.I) and not re.search(r'weekend|weeks|per week', titre, re.I):
        return 7
    m = re.search(r'\b2 weekends\b', titre, re.I)
    if m:
        return 4
    nums = {int(x) for x in JOURS.findall(page[:60000]) if 1 <= int(x) <= 30}
    if len(nums) == 1:
        return nums.pop()
    if e['ecole'] not in ('Ultra Sailing', 'Seven Seas School of Yachting'):
        return None
    # pages de ces deux écoles, une offre par page : le nombre de jours qui domine la page
    c = collections.Counter(int(x) for x in JOURS.findall(page[:60000]) if 1 <= int(x) <= 30).most_common(2)
    if c and c[0][1] >= 2 and (len(c) == 1 or c[0][1] >= 2 * c[1][1]):
        return c[0][0]
    return None


vide = [e for e in L if e.get('duree_jours') in (None, '', []) and not e.get('hors_offre')]
from concurrent.futures import ThreadPoolExecutor
liens = sorted({e['lien'] for e in vide})
with ThreadPoolExecutor(16) as ex:
    cache = dict(zip(liens, ex.map(lire, liens)))
# pages d'index (plusieurs offres par page) : un nombre trouve dans la page ne prouve rien
partages = collections.Counter(e['lien'] for e in vide)
SANS_PAGE = re.compile(r'settimane|noleggio|bareboat|holiday|holidays|turkije|flottielje|voorbereiding|courses-in|regatta|schedule', re.I)
n = 0
for e in vide:
    page = cache.get(e['lien'], '')
    if SANS_PAGE.search(e['lien'] + ' ' + e['titre']):
        page = ''
    v = explicite(e, page)
    if v:
        n += 1
        print(v, '|', e['ecole'][:14], '|', e['titre'][:60])
        if '--ecrire' in sys.argv:
            e['duree_jours'] = v
            e['duree_src'] = 'page'
print('remplis:', n, '/', len(vide))
if '--ecrire' in sys.argv:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
