import re, os, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
for f in ('carte-leman/carte-leman-modes.html', 'projets/sailingmore/site/carte.html'):
    t = open(os.path.join(R, f), encoding='utf-8').read()
    print(f, len(t))
    for m in re.finditer(r'<body[^>]*>|</body>|<main[^>]*>|<noscript>|<h1[^>]*>[^<]*|<footer', t):
        print('  ', m.start(), m.group(0)[:100])
    print('  overflow:', [t[m.start()-60:m.start()+40].replace('\n', ' ') for m in re.finditer('overflow:hidden', t)][:3])
    print('  tail:', t[-700:].replace('\n', ' '))
t = open(os.path.join(R, 'projets/sailingmore/site/carte.html'), encoding='utf-8').read()
m = re.search(r'<script id="d" type="application/json">(.*?)</script>', t, re.S)
d = json.loads(m.group(1)); print(d['ports']); print(d['ports_osm'][:5]); print(d['balises'][:3])
i = t.find('application/ld+json'); print(t[i:i+400])
