"""Sonde (lecture seule) : pour chaque offre sans date, extrait les lignes de la page portant une date avec 2026/2027."""
import json, re, html, urllib.request, concurrent.futures as cf
d = json.load(open('projets/sailingmore/stages.json'))
m = [e for e in d['offres'] if not e.get('debut') and not e.get('hors_offre')]
urls = sorted({e['lien'] for e in m})
DATE = re.compile(r'\b\d{1,2}[./]\s?\d{1,2}[./](?:20)?2[67]\b|\b20(?:26|27)-\d\d-\d\d\b|'
                  r'\b\d{1,2}(?:st|nd|rd|th|\.|er|º)?\s*(?:de |-\s*\d{1,2}\.?\s*)?(?:jan|feb|fév|mar|mär|maa|apr|avr|abr|may|mai|mei|magg|jun|jui|giu|jul|lug|aug|ago|aoû|sep|set|oct|okt|ott|nov|dec|dez|déc|dic|enero|marzo|mayo)\w*\.?,?\s*(?:de )?20(?:26|27)', re.I)

def lire(u):
    try:
        r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        h = urllib.request.urlopen(r, timeout=20).read().decode('utf8', 'replace')
    except Exception as x:
        return u, None, str(x)[:60]
    ld = re.findall(r'"startDate"\s*:\s*"([^"]+)"', h)
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    t = re.sub(r'</(tr|li|p|div|h\d|option)>|<br\s*/?>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    L = [re.sub(r'\s+', ' ', x).strip() for x in t.split('\n')]
    L = [x for x in dict.fromkeys(L) if x and DATE.search(x)]
    return u, {'ld': ld, 'lignes': L, 'texte': re.sub(r'\s+', ' ', t)}, None

with cf.ThreadPoolExecutor(8) as ex:
    res = {u: (v, err) for u, v, err in ex.map(lire, urls)}
json.dump(res, open('scripts/_t14_cache.json', 'w'), ensure_ascii=False)
n = 0
for e in m:
    v, err = res[e['lien']]
    if v and (v['ld'] or v['lignes']):
        n += 1
print(len(m), 'offres, pages en erreur', sum(1 for v, e in res.values() if e), 'offres avec date visible', n)
vus = set()
for e in sorted(m, key=lambda e: e['ecole_slug']):
    v, err = res[e['lien']]
    if v and (v['ld'] or v['lignes']):
        print('##', e['ecole_slug'], '|', e['titre'][:60], '|', e['lien'])
        if v['ld']: print('  LD', v['ld'][:4])
        if e['lien'] not in vus:
            for l in v['lignes'][:5]: print('  ', l[:170])
        vus.add(e['lien'])
