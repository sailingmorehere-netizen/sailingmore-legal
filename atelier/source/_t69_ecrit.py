import json, os, re
P = 'projets/sailingmore/stages.json'
raw = open(P, encoding='utf-8').read()
d = json.loads(raw)
key = next(k for k, x in d.items() if isinstance(x, list) and len(x) > 900)
L = d[key]
DATES = {429: '2026-12-05', 485: '2026-12-12', 537: '2027-01-19'}
n = 0
for i, e in enumerate(L):
    f = f'/tmp/t69/{i}.html'
    if os.path.exists(f) and os.path.getsize(f) > 1000 and e.get('ecole_slug') in {'solentboat', 'tiptop', 'sailway', 'grossefreiheit', 'oltremare', '7seas'}:
        e['verifie'] = '2026-12-02'
        n += 1
    if i in DATES:
        e['debut'] = DATES[i]
ind = 2 if raw.startswith('{\n  "') else None
if ind is None and '\n' in raw[:5]:
    ind = 1
open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=ind) + ('\n' if raw.endswith('\n') else ''))
print(key, n)
