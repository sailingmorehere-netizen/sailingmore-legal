"""Variantes Shopify (lagoo) des offres sans date, lecture seule."""
import json, urllib.request
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
for e in d['offres']:
    if not e.get('debut') and not e.get('hors_offre') and 'lagoo.ch/products/' in e['lien']:
        try:
            p = json.load(urllib.request.urlopen(urllib.request.Request(e['lien'] + '.js', headers={'User-Agent': 'Mozilla/5.0'}), timeout=20))
        except Exception as x:
            print(e['lien'], x); continue
        print('##', e['titre'][:60], e['lien'])
        for v in p['variants'][:6]:
            print('  ', v['available'], v['title'])
