import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, 'projets/sailingmore/site/stages-proches.json')
raw = open(F, encoding='utf-8').read()
print(repr(raw[:160]))
d = json.loads(raw)
P = {91: 590, 92: 350, 93: 350, 96: 1295, 97: 555, 98: 555, 99: 1295, 137: 145, 139: 200, 140: 350, 141: 410,
     142: 680, 144: 210, 178: 79.5, 179: 380, 181: 400, 182: 380, 193: 1100, 336: 110}
for i, p in P.items():
    assert d['o'][i][8] in (None, '', 0)
    d['o'][i][8] = float(p)
compact = ', ' not in raw[:200] and ': ' not in raw[:60]
sep = (',', ':') if compact else (', ', ': ')
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=sep))
print('ok', len(P), 'compact' if compact else 'spaced')
