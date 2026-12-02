"""Tâche 41 : lit (GET seul) la page `lien` des offres sans lieu et sort les passages qui nomment un lieu."""
import html, json, re, subprocess, sys

L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
MOTS = re.compile(r"(based (?:in|at|out of)|departs? from|start(?:s|ing)? (?:and|in|from|at)|meet(?:ing)? (?:point|in|at)|"
                  r"marina|harbou?r|port de|au départ|départ de|base[ds]? |lieu|locatie|haven|vertrek|Tortola|"
                  r"Road Town|Nanny Cay|St\.? Thomas|Hodges|La Rochelle|Gosport|Southampton|Lymington)", re.I)

args = sys.argv[1:]
vus = set()
for i, o in enumerate(L):
    if o.get('lieu') or (args and str(i) not in args):
        continue
    r = subprocess.run(['curl', '-sL', '-m', '25', '-A', 'Mozilla/5.0', '-w', '\n__CODE__%{http_code}', o['lien']],
                       capture_output=True, text=True, errors='replace').stdout
    corps, _, code = r.rpartition('\n__CODE__')
    t = re.sub(r'(?is)<(script|style|svg|noscript)\b.*?</\1>', ' ', corps)
    t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)))
    print(f"\n### {i} [{code}] {len(t)}c hors={bool(o.get('hors_offre'))} {o['ecole_slug']} {o['pays']} | {o['titre']}\n{o['lien']}")
    fin, n = -1, 0
    for m in MOTS.finditer(t):
        if m.start() < fin:
            continue
        ex = t[max(0, m.start() - 90):m.end() + 130]
        fin = m.end() + 130
        if ex in vus:
            continue
        vus.add(ex)
        print('  -', ex)
        n += 1
        if n >= 7:
            break
