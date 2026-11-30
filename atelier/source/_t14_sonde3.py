"""Sonde 3 (lecture seule) : pages calendrier désignées par les écoles."""
import re, sys, html, urllib.request

def lire(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')

for u in sys.argv[1:]:
    print('=====', u)
    try:
        h = lire(u)
    except Exception as x:
        print('ERR', x); continue
    if h.lstrip().startswith(('{', '[')):
        print(len(h), h[:2500]); continue
    for pat in (r'fareharbor\.com[^"\'<> ]{5,120}', r'"(?:startDate|start_date|startTime)"\s*:\s*"[^"]+"', r'data-(?:event|date|course)[\w-]*="[^"]{4,60}"'):
        f = list(dict.fromkeys(re.findall(pat, html.unescape(h))))
        if f: print(len(f), f[:8])
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    t = re.sub(r'</(tr|li|p|div|h\d|option)>|<br\s*/?>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    L = [x for x in (re.sub(r'\s+', ' ', y).strip() for y in t.split('\n')) if x]
    I = [i for i, x in enumerate(L) if re.search(r'202[67]', x)]
    vus = set()
    for i in I[:30]:
        for j in range(max(0, i - 2), min(len(L), i + 2)):
            if j not in vus:
                vus.add(j); print('  ', L[j][:150])
    print('lignes datées', len(I))
