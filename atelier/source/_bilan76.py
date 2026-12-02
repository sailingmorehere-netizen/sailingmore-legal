import re, sys, os, json
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'site')
PAGES = ['index', 'stages', 'regates', 'carte', 'cours', 'ports', 'bateaux', 'lexique', 'regles-de-course',
         'chants-de-marin', 'equivalences', 'jeux', 'clubs', 'comparatif-stages', 'bourse-equipiers', 'annonceurs']
def meta(t, n):
    m = re.search(r'<meta\s+[^>]*?(?:property|name)="%s"[^>]*?>' % re.escape(n), t, re.I)
    if not m: return None
    c = re.search(r'content="([^"]*)"', m.group(0)); return c.group(1) if c else ''
def types(b):
    o = []
    if isinstance(b, list):
        for x in b: o += types(x)
    elif isinstance(b, dict):
        if '@graph' in b: o += types(b['@graph'])
        t = b.get('@type'); o += t if isinstance(t, list) else [t]
    return [x for x in o if x]
for p in PAGES:
    f = os.path.join(S, p + '.html')
    if not os.path.exists(f): print(p, 'ABSENT'); continue
    t = open(f, encoding='utf-8').read()
    b = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    w = len(re.sub(r'<[^>]+>', ' ', b).split())
    liens = len(re.findall(r'<a\s[^>]*href="(/[^"#]*|[^"#:]*\.html[^"]*)"', b))
    ts = set()
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', t, re.S):
        try: ts |= set(types(json.loads(m.group(1))))
        except Exception: ts.add('ERREUR')
    ti = re.search(r'<title[^>]*>(.*?)</title>', t, re.S)
    print('%-18s mots %6d liens %4d dM %d alt %d ogt %d ogd %d ogi %d ogu %d title %s desc %s | %s' % (
        p, w, liens, 'dateModified' in t, bool(meta(t, 'og:image:alt')), bool(meta(t, 'og:title')),
        bool(meta(t, 'og:description')), bool(meta(t, 'og:image')), bool(meta(t, 'og:url')),
        len(ti.group(1).strip()) if ti else None, len(meta(t, 'description') or ''), sorted(ts)))
