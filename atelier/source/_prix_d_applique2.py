import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, 'projets/sailingmore/site/stages-proches.json')
d = json.load(open(F, encoding='utf-8'))
assert d['o'][260][8] in (None, '', 0)
d['o'][260][8] = 310.0
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
