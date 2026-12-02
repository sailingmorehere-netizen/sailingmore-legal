import re, json, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore')
t = open(S + '/site/carte.html', encoding='utf-8').read()
m = re.search(r'<script id="d" type="application/json">(.*?)</script>', t, re.S)
d = json.loads(m.group(1))
print(type(d), list(d)[:20] if isinstance(d, dict) else len(d))
for k, v in d.items():
    print(k, type(v).__name__, len(v) if hasattr(v, '__len__') else v)
    if isinstance(v, list) and v: print('   ', json.dumps(v[0], ensure_ascii=False)[:300])
    if isinstance(v, dict): print('   ', list(v)[:6])
print(t[:3400].replace('\n', ' ')[-1800:])
i = t.find('<body'); print(t[i:i+2500])
print(os.path.exists(S + '/carte-leman/carte-leman-modes.html'))
