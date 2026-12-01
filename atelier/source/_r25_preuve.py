"""Preuve hors du site : tout se passe en mémoire ou dans un dossier temporaire."""
import sys, glob, os, re, tempfile, json
from pathlib import Path
sys.path.insert(0, 'scripts')
import socle_seo as s, sitemap_site
S = 'projets/sailingmore/site'
vues = instables = redates = longs = courts = descs = 0
for f in glob.glob(S + '/**/*.html', recursive=True):
    r = os.path.relpath(f, S); t = open(f, encoding='utf-8').read()
    if 'noindex' in (s._meta(t, 'robots') or '') or re.search('http-equiv="refresh"', t) or '<html' not in t.lower():
        continue
    vues += 1
    n, _, e = s.dater(t, r, None, f)
    n2, _, e2 = s.dater(n, r, e, f)
    instables += (n2 != n or e2 != e)
    # un changement d'habillage ne redate pas
    habille = n.replace('</head>', '<style>body{x:1}</style></head>')
    redates += s.dater(habille, r, dict(e, date='2026-01-01'), f)[2]['date'] != '2026-01-01'
    ti = re.search(r'<title[^>]*>(.*?)</title>', n, re.S)
    longs += not (ti and 15 <= len(ti.group(1).strip()) <= 65)
    d = len(s._meta(n, 'description') or '')
    courts += d < 60; descs += d > 165
    if d < 60 or not (ti and 15 <= len(ti.group(1).strip()) <= 65):
        print('RESTE', r, '|', ti and ti.group(1), '|', s._meta(n, 'description'))
    if r in ('chant-cheer-ly-men.html', 'ecole-as-performance-academy.html'):
        print(r, '|', ti.group(1), '|', s._meta(n, 'description'))
print(f'pages {vues} · instables {instables} · redatées par habillage {redates} · titres hors bornes {longs} · desc <60 {courts} · desc >165 {descs}')
with tempfile.TemporaryDirectory(dir='.') as tmp:
    a, pub = Path(tmp) / 'site', Path(tmp) / 'publie'
    a.mkdir(); pub.mkdir()
    page = '<html lang="fr"><head><title>Une page de contrôle</title></head><body><main><p>Texte.</p></main></body></html>'
    vieux = s.reparer(page, 'index.html', '2026-01-01')[0]
    (pub / 'index.html').write_text(vieux); (a / 'index.html').write_text(page)
    s.passer(a, precedent=pub)
    print('sans mémoire, contenu égal :', s.lire_dates(a)['index.html']['date'])
    sitemap_site.fusionner(a)
    print('lastmod :', re.findall(r'<lastmod>(.*?)<', (a / 'sitemap.xml').read_text()))
    (a / 'index.html').write_text(page.replace('Texte.', 'Texte neuf.'))
    s.passer(a, precedent=pub)
    print('contenu changé :', s.lire_dates(a)['index.html']['date'])
