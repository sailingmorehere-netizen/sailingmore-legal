import json, os, re, subprocess, html
from urllib.parse import urljoin
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(os.path.join(R, 'projets/sailingmore/site/go-liens.json')))
d = json.load(open(os.path.join(R, 'projets/sailingmore/site/stages-proches.json')))
for i in [71,96,137,139,140,178,181,223,260,262,312,336]:
    o = d['o'][i]
    url = g[re.search(r'id=(\w+)', o[10]).group(1)]
    t = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', url], capture_output=True).stdout.decode('utf-8', 'replace')
    seen = set()
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, re.S):
        h, txt = m.group(1), re.sub(r'<[^>]+>', '', m.group(2)).strip()
        if re.search(r'preis|tarif|price|prezz|precio|prix|kosten|tariffe', h + txt, re.I) and h not in seen:
            seen.add(h); print(i, o[4], '|', txt[:40], '|', urljoin(url, h))
