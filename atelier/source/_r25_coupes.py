import sys, re, glob, os, collections, html
sys.path.insert(0, 'scripts')
import socle_seo as s
S = 'projets/sailingmore/site'
fam = collections.defaultdict(list); desc = collections.defaultdict(list); img = collections.Counter(); ex = {}
def famille(r):
    if '/' in r: return r.split('/')[0] + '/'
    return r.split('-')[0].replace('.html', '')
for f in sorted(glob.glob(S + '/**/*.html', recursive=True)):
    r = os.path.relpath(f, S)
    t = open(f, encoding='utf-8').read()
    if 'noindex' in (s._meta(t, 'robots') or '') or re.search('http-equiv="refresh"', t) or '<html' not in t.lower():
        continue
    n, c = s.reparer(t, r, '2026-12-01')
    g = lambda h: html.unescape((re.search(r'<title[^>]*>(.*?)</title>', h, re.S) or [0, ''])[1]).strip()
    if g(t) != g(n): fam[famille(r)].append((r, g(t), g(n)))
    a, b = s._meta(t, 'description'), s._meta(n, 'description')
    if a != b: desc[famille(r)].append((r, a, b))
    if 'image de partage posée' in c:
        u = s._meta(n, 'og:image'); img[u.rsplit('.', 1)[-1]] += 1; ex.setdefault(u.rsplit('.', 1)[-1], (r, u))
for k, v in fam.items():
    print('== TITRE', k, len(v))
    for x in v[:3] + v[-2:]: print('  ', x[0], '\n     <', x[1], '\n     >', x[2])
for k, v in desc.items():
    print('== DESC', k, len(v))
    for x in v[:2]: print('  ', x[0], '\n     <', x[1], '\n     >', x[2])
print(img, ex)
