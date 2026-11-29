import json, os, glob, hashlib
B = '/opt/data/cache/claude-nuit/travail/projets/sailingmore/'
d = json.load(open(B + 'stages.json', encoding='utf-8'))
O = d['offres']
used = {e['image'] for e in O if e.get('image')}
fs = {'stages-img/' + os.path.basename(p) for p in glob.glob(B + 'site/stages-img/*')}
orph = {os.path.basename(p).split('.')[0] for p in fs - used}
allh = {os.path.basename(p).split('.')[0] for p in fs}
hits = {}
for e in O:
    for nom in ('md5', 'sha1', 'sha256'):
        for champ in ('lien', 'titre'):
            h = getattr(hashlib, nom)(e[champ].encode()).hexdigest()[:16]
            if h in allh:
                hits[(nom, champ)] = hits.get((nom, champ), 0) + 1
print('hash hits', hits)
print('cités absents', used - fs)
print(len(orph))
print([k for k in os.listdir(B + 'images-src')][:10] if os.path.isdir(B + 'images-src') else 'no')
print(sum(1 for e in O if e.get('image_src') == 'ecole'), sum(1 for e in O if e.get('image_src') == 'stage'))
