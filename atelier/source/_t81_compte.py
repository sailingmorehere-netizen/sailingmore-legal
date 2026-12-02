import glob, re, collections, sys
pat = re.compile(r'e23a3e|0f2a3c|0f2438|0b1d2a')
fich = sorted(glob.glob('projets/sailingmore/site/*.html'))
n = 0
cnt = collections.Counter()
for f in fich:
    t = open(f, encoding='utf-8', errors='replace').read()
    m = pat.findall(t)
    if m:
        n += 1
        cnt.update(m)
print('pages', len(fich), 'avec ancienne palette', n, dict(cnt))
