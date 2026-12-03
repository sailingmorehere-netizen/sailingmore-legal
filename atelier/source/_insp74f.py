import json, os, collections
os.chdir('/opt/data/cache/claude-nuit/travail')
cur = {}
for o in json.load(open('projets/sailingmore/stages.json'))['offres']:
    cur.setdefault((o.get('lien'), o.get('titre')), o)
old = {}
for o in json.load(open('cache/stages.avant-t58.json'))['offres']:
    old.setdefault((o.get('lien'), o.get('titre')), o)
for k, x in old.items():
    o = cur.get(k)
    if not o:
        print('ABSENTE', k[1][:50], k[0][-50:])
        continue
    for c in sorted(set(x) | set(o)):
        if x.get(c) != o.get(c):
            print(int(not o.get('hors_offre')), k[1][:36], '|', c, '| t58=', str(x.get(c))[:50], '| now=', str(o.get(c))[:50])
print('NEUVES', len(set(cur) - set(old)))
