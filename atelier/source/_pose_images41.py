"""Tache 41 : pose `image` sur les offres de stages sans image.
1) une offre sans image reprend l'image deja posee sur une offre de la MEME ecole (image_src='ecole') ;
2) les quatre ecoles sans aucune image (De Bird, Rueckenwind, Weber, Zeezeil) recoivent og-image.jpg,
   l'image du site lui-meme, deja dans le projet (image_src='site') - retirable par filtre sur image_src."""
import json, shutil
from pathlib import Path

F = Path(__file__).resolve().parent.parent / 'projets/sailingmore/stages.json'
shutil.copyfile(F, F.with_name('stages.json.bak-avant-41'))
d = json.loads(F.read_text(encoding='utf-8'))
O = d['offres']
par_ecole = {}
for e in O:
    if e.get('image') and e['image'] != 'og-image.jpg':
        par_ecole.setdefault(e['ecole_slug'], e['image'])
SITE = {'debirt', 'rueckenwind', 'weber', 'zeezeil'}
n1 = n2 = 0
for e in O:
    if e.get('image'):
        continue
    s = e['ecole_slug']
    if s in par_ecole:
        e['image'], e['image_src'] = par_ecole[s], 'ecole'
        n1 += 1
    elif s in SITE:
        e['image'], e['image_src'] = 'og-image.jpg', 'site'
        n2 += 1
F.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('image de la meme ecole :', n1, '| og-image du site :', n2)
