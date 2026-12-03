"""GET seul des pages des offres actives sans duree_jours ; cache dans cache/n74-pages ; extraits autour des mots de durée."""
import json, os, re, html, hashlib, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
R = '/opt/data/cache/claude-nuit/travail'
C = R + '/cache/n74-pages'
os.makedirs(C, exist_ok=True)
d = json.load(open(R + '/projets/sailingmore/stages.json'))
v = [x for x in d['offres'] if not x.get('hors_offre') and not x.get('duree_jours')]
liens = sorted({x['lien'] for x in v})


def lire(u):
    f = C + '/' + hashlib.md5(u.encode()).hexdigest() + '.html'
    if os.path.exists(f):
        return open(f, encoding='utf-8').read()
    try:
        t = urllib.request.urlopen(u, timeout=20).read().decode('utf-8', 'ignore')
    except Exception as e:
        t = 'ERREUR ' + str(e)[:80]
    open(f, 'w', encoding='utf-8').write(t)
    return t


with ThreadPoolExecutor(8) as ex:
    P = dict(zip(liens, ex.map(lire, liens)))
M = re.compile(r'(?i)(duration|durée|dauer|duur|durata|duración|duração|trajanje|időtartam|kesto)\b')
print(collections.Counter(p[:40] for p in P.values() if p.startswith('ERREUR')))
vus = set()
for x in sorted(v, key=lambda x: x['ecole']):
    p = P[x['lien']]
    if p.startswith('ERREUR') or x['lien'] in vus:
        continue
    vus.add(x['lien'])
    t = re.sub(r'(?s)<(script|style|nav|footer)\b.*?</\1>', ' ', p)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    s = [t[max(0, m.start() - 30):m.end() + 70] for m in list(M.finditer(t))[:3]]
    if s:
        print('##', x['ecole'][:14], '|', x['titre'][:60], '|', x['lien'])
        for z in s:
            print('    ', z)
