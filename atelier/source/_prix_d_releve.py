import json, os, re, subprocess, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(os.path.join(R, 'projets/sailingmore/site/go-liens.json')))
d = json.load(open(os.path.join(R, 'projets/sailingmore/site/stages-proches.json')))
IDX = [71,72,91,92,93,94,96,97,98,99,137,138,139,140,141,142,143,144,178,179,180,181,182,183,192,193,194,196,223,260,262,312,336]
P = re.compile(r'(?:(?:ab|à partir de|desde|da|from|a partir de|dès|ca\.?)\s*)?(?:€\s*\d[\d.,]*|\d[\d.,]*\s*(?:€|EUR|euros?))', re.I)
for i in IDX:
    o = d['o'][i]
    url = g[re.search(r'id=(\w+)', o[10]).group(1)]
    r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', url], capture_output=True)
    t = r.stdout.decode('utf-8', 'replace')
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = re.sub(r'\s+', ' ', t)
    hits = []
    for m in P.finditer(t):
        hits.append(t[max(0, m.start()-50):m.end()+20])
        if len(hits) >= 5: break
    print('##', i, o[4], '|', o[3][:40], len(t))
    for h in hits: print('   ', h)
