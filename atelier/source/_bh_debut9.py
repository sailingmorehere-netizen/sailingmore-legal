#!/usr/bin/env python3
import re, urllib.request, json
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
for e in d['offres']:
    if 'bhmarine.co.uk' in e['lien'] and not e.get('debut'):
        h = urllib.request.urlopen(urllib.request.Request(e['lien'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
        print('##', e['titre'], e.get('duree_jours'), re.findall(r'<title>([^<]*)', h)[:1])
        for k in ('Upcoming', 'upcoming'):
            pass
        P = re.findall(r'\[\\?"(202[67]-\d\d-\d\dT[\d:]+)\\?",\\?"(202[67]-\d\d-\d\dT[\d:]+)\\?"\]', h)
        print(len(P), P[:10])
        i = h.find(P[0][0]) if P else -1
        if i >= 0:
            print(h[i-1200:i+100])
