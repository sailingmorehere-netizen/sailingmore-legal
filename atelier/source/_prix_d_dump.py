import json, os, re, subprocess, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(os.path.join(R, 'projets/sailingmore/site/go-liens.json')))
d = json.load(open(os.path.join(R, 'projets/sailingmore/site/stages-proches.json')))
IDX = [71,72,91,92,93,94,96,97,98,99,137,138,139,140,141,142,143,144,178,179,180,181,182,183,192,193,194,196,223,260,262,312,336]
D = os.path.join(R, 'tmp_prix_d'); os.makedirs(D, exist_ok=True)
for i in IDX:
    o = d['o'][i]
    url = g[re.search(r'id=(\w+)', o[10]).group(1)]
    r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', url], capture_output=True)
    t = r.stdout.decode('utf-8', 'replace')
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = re.sub(r'\s+', ' ', t)
    open(os.path.join(D, f'{i}.txt'), 'w').write(t)
    # lignes contenant un montant plausible
    for m in re.finditer(r'\d[\d.,\' ]*\s*(?:€|EUR|Euro|CHF|Fr\.|,-|\.-)|(?:€|EUR|CHF)\s*\d', t):
        print(i, '...', t[max(0, m.start()-60):m.end()+25])
