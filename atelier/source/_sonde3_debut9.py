#!/usr/bin/env python3
"""Tâche 9 : dates 2027 cachées dans le HTML brut (JSON, attributs) et variantes Shopify."""
import json, re, html, urllib.request, concurrent.futures as cf
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
urls = sorted({e['lien'] for e in d['offres'] if not e.get('debut') and not e.get('hors_offre')})


def lit(u):
    try:
        v = u.split('?')[0] + '.js' if 'lagoo.ch/products/' in u else u
        h = urllib.request.urlopen(urllib.request.Request(v, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read(3000000).decode('utf8', 'replace')
    except Exception:
        return u, []
    h = html.unescape(h)
    if v.endswith('.js'):
        j = json.loads(h)
        return u, ['variante %s dispo=%s' % (x['title'], x['available']) for x in j['variants'] if re.search(r'\d\d?\.\d\d?|202[67]', x['title'])][:8]
    out = []
    for x in re.finditer(r'2027-\d\d-\d\d|\b\d{1,2}[./-]\d{1,2}[./-]2027|2027[./]\d\d[./]\d\d|\b20270[1-9]\d\d\b', h):
        s = h[max(0, x.start()-70):x.end()+30]
        if re.search(r'publish|modified|Valid|expire|updated|created|uploads|2027-12-31|31\.10\.2027|31/10/2027', s, re.I):
            continue
        out.append(re.sub(r'\s+', ' ', s))
    return u, out[:4]


vus = set()
with cf.ThreadPoolExecutor(8) as p:
    for u, o in p.map(lit, urls):
        o = [s for s in o if s not in vus]
        vus.update(o)
        if o:
            print('##', u)
            for s in o[:3]:
                print('  «', s, '»')
