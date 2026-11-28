import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(os.path.join(R, 'projets/sailingmore/site/go-liens.json')))
d = json.load(open(os.path.join(R, 'projets/sailingmore/site/stages-proches.json')))
for i in [71,72,91,92,93,94,96,97,98,99,137,138,139,140,141,142,143,144,178,179,180,181,182,183,192,193,194,196,223,260,262,312,336]:
    o = d['o'][i]
    print(i, o[4], '|', o[3][:40], '|', g.get(re.search(r'id=(\w+)', o[10]).group(1)))
