import json, re
from pathlib import Path
d = json.load(open('projets/sailingmore/stages.json'))
n = 0
for f in sorted(Path('cache/t16').glob('*.html'), key=lambda p: int(p.stem)):
    h = f.read_text('utf-8', 'replace')
    v = re.findall(r'(?:"price"\s*:\s*"?[1-9][\d.]*|itemprop="price"[^>]*content="[1-9][\d.]*|price:amount"[^>]*content="[1-9][\d.]*|data-price="[1-9][\d.]*)', h)
    if v:
        o = d['offres'][int(f.stem)]; n += 1
        print(f.stem, o['ecole'], o['titre'][:45], int(bool(o.get('hors_offre'))), v[:6])
print(n, 'pages avec prix en balisage')
