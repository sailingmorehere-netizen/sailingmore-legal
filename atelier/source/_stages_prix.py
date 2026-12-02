import json, re, subprocess, sys, html
d = json.load(open('projets/sailingmore/stages.json'))
L = d['offres']
ecoles = sys.argv[1:]
cache = {}
def page(u):
    if u not in cache:
        try:
            r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', u], capture_output=True, timeout=30)
            t = r.stdout.decode('utf-8', 'ignore')
        except Exception as e:
            t = ''
        t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', t)
        t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
        cache[u] = re.sub(r'\s+', ' ', t)
    return cache[u]
for i, o in enumerate(L):
    if o.get('prix_eur') not in (None, '', 0): continue
    if ecoles and not any(e.lower() in o['ecole'].lower() for e in ecoles): continue
    t = page(o['lien'])
    ms = [t[max(0, m.start()-40):m.end()+25] for m in re.finditer(r'(€|£|CHF|EUR|GBP)\s?\d[\d.,\s]*|\d[\d.,]*\s?(€|£|EUR|GBP|CHF)', t)][:3]
    print(i, o['ecole'], '|', o['titre'][:50], '|', o['lien'], '| len', len(t))
    for m in ms: print('    ', m)
