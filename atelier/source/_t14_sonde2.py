"""Sonde 2 (lecture seule) : par école, cherche une autre source (calendrier, widget de réservation, API)."""
import json, re, sys, html, urllib.request, urllib.parse as up
d = json.load(open('projets/sailingmore/stages.json'))
m = [e for e in d['offres'] if not e.get('debut') and not e.get('hors_offre')]
for s in sys.argv[1:]:
    L = [e for e in m if e['ecole_slug'] == s]
    print('=====', s, len(L))
    liens, iframes, motifs = set(), set(), set()
    for e in L[:5] + L[-4:]:
        try:
            h = urllib.request.urlopen(urllib.request.Request(e['lien'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read().decode('utf8', 'replace')
        except Exception as x:
            print('ERR', x, e['lien']); continue
        print('-', e['titre'][:60], e['lien'], len(h))
        for a in re.findall(r'href=["\']([^"\']+)', h):
            if re.search(r'calend|date|termin|schedule|kalend|agenda|availab|book', a, re.I) and not re.search(r'\.(css|js|png|ico)|update|wp-json', a):
                liens.add(up.urljoin(e['lien'], a))
        iframes.update(re.findall(r'<iframe[^>]+src=["\']([^"\']+)', h))
        motifs.update(re.findall(r'coursecall|bookwhen|arlo|fareharbor|checkfront|rezdy|bookinglive|admin-ajax\.php|/wp-json/[\w/-]{3,40}|data-product_variations|courses?_dates?[\w-]*', h, re.I))
    for x in sorted(liens)[:15]: print('  L', x[:150])
    for x in sorted(iframes)[:6]: print('  F', x[:200])
    print('  M', sorted(motifs)[:15])
