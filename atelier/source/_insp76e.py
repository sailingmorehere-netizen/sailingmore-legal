import re, os, json
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'site')
for f in ('regles-de-course', 'lexique', 'bateaux', 'chants-de-marin', 'equivalences'):
    t = open(os.path.join(S, f + '.html'), encoding='utf-8').read()
    print('==', f, 'author' in t, 'dateModified' in t)
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', t, re.S):
        j = json.loads(m.group(1))
        nodes = j.get('@graph', [j]) if isinstance(j, dict) else j
        tys = {}
        for n in nodes:
            tys[n.get('@type')] = tys.get(n.get('@type'), 0) + 1
        print('  blocs', tys)
        for n in nodes:
            if n.get('@type') in ('WebPage', 'CollectionPage', 'Article', 'ImageObject') and tys[n['@type']] < 3:
                print('   ', {k: (v if len(json.dumps(v)) < 90 else '...') for k, v in n.items()})
                break
t = open(os.path.join(S, 'chants-de-marin.html'), encoding='utf-8').read()
print(len(re.findall(r'"contentUrl":"(?!https?://)[^"]*"', t)), re.findall(r'"contentUrl":"[^"]*"', t)[:3])
print(len(re.findall(r'"(?:contentUrl|thumbnailUrl|image|url)":"(?:wikipedia|commons)[^"]*"', t)))
