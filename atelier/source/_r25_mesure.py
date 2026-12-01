import sys, json, re, glob, os, collections, html
sys.path.insert(0, 'scripts')
import socle_seo as s
S = 'projets/sailingmore/site'
print(s.passer(ecrire=False))
d = json.load(open(S + '/.dates-modif.json'))
print('mémoire', len(d), collections.Counter(v['date'] for v in d.values()).most_common(8))
titres = collections.defaultdict(list); n = 0; hors = []
for f in glob.glob(S + '/**/*.html', recursive=True):
    t = open(f, encoding='utf-8').read()
    if 'noindex' in (s._meta(t, 'robots') or '') or re.search('http-equiv="refresh"', t) or '<html' not in t.lower():
        continue
    n += 1
    m = re.search(r'<title[^>]*>(.*?)</title>', t, re.S | re.I)
    ti = html.unescape(m.group(1)).strip() if m else ''
    titres[ti].append(os.path.relpath(f, S))
    if not 15 <= len(m.group(1).strip() if m else '') <= 65:
        hors.append((os.path.relpath(f, S), ti))
print('indexables', n, 'titres distincts', len(titres), 'hors bornes', len(hors), hors[:5])
dup = {k: v for k, v in titres.items() if len(v) > 1}
print('groupes en double', len(dup), 'pages', sum(map(len, dup.values())))
for k, v in sorted(dup.items(), key=lambda x: -len(x[1]))[:30]:
    print(len(v), repr(k), v[:3])
