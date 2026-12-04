import json, re
from pathlib import Path
d = json.load(open('projets/sailingmore/stages.json'))
for i in (116, 187, 192, 222, 255, 284, 278, 519, 862, 887):
    o = d['offres'][i]
    t = Path(f'cache/t16/{i}.txt').read_text()
    print('\n=====', i, json.dumps({k: o.get(k) for k in ('titre','type','niveau','debut','duree_jours','devise')}, ensure_ascii=False))
    if i == 116:
        for m in list(re.finditer(r'(?i)camp', t))[-8:]: print('  ', t[m.start()-80:m.start()+150])
        print(t[2200:4200])
    elif i == 222:
        for m in list(re.finditer('£', t))[:30:2]: print('  ', t[max(0,m.start()-200):m.start()+40])
    else:
        m = re.search(r'€|LEI', t[300:])
        a = m.start()+300 if i not in (887,) else t.find('TARIF')
        print(t[max(0,a-1200):a+700])
# prix cachés dans le balisage des pages sans montant visible
for f in sorted(Path('cache/t16').glob('*.html'), key=lambda p: int(p.stem)):
    h = f.read_text('utf-8', 'replace')
    v = re.findall(r'(?:"price"\s*:\s*"?[1-9][\d.]*|itemprop="price"[^>]*content="[1-9][\d.]*|product:price:amount"[^>]*content="[1-9][\d.]*)', h)
    if v:
        o = d['offres'][int(f.stem)]
        print('BALISE', f.stem, o['ecole'], o['titre'][:40], v[:5])
