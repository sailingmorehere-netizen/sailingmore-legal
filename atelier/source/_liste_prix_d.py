import json, os, sys
sys.argv = ['x', 'prix_d']
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, 'scripts/verifie_stages_champ.py')).read()
ns = {}
exec(src[src.index('LOTS = {'):src.index('COL =')], ns)
d = json.load(open(os.path.join(R, 'projets/sailingmore/site/stages-proches.json')))
print(d.keys())
for i, o in enumerate(d['o']):
    if o[4] in ns['LOTS']['prix_d'] and o[8] in (None, '', 0):
        print(i, o)
