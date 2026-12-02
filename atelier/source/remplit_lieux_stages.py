import json, re, subprocess, html
P = 'projets/sailingmore/stages.json'
d = json.load(open(P, encoding='utf-8'))
L = d if isinstance(d, list) else d['offres']
def txt(u):
    r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', u], capture_output=True, text=True).stdout
    t = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r, flags=re.S))
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))
n = 0
for i, o in enumerate(L):
    if o.get('lieu') not in (None, '', 0):
        continue
    t = txt(o['lien'])
    lieu = None
    if o.get('ecole_slug') == 'seafarer' and re.search(r'Get a quote .{0,120}?Greece · Croatia · (UK|United Kingdom)', t):
        lieu = 'Grèce, Croatie, Royaume-Uni'
    elif o.get('ecole_slug') == 'alturavela' and 'Isole Pontine, Argentario, le Isole Eolie, Sardegna del Sud, la Costa Azzurra' in t:
        lieu = 'Isole Pontine, Argentario, Eolie, Sardaigne du Sud, Côte d\'Azur'
    elif o.get('ecole_slug') == 'lowlife' and len(re.findall('Bretagne sud', t, re.I)) >= 2:
        lieu = 'Bretagne sud'
    if lieu:
        o['lieu'] = lieu
        n += 1
        print(i, o['titre'][:45], '->', lieu)
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(n)
