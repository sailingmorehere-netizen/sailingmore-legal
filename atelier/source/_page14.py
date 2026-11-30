"""GET d'une page : texte (tronqué) et liens utiles. Usage : _page14.py [-n=N] [-l=motif] url..."""
import re, sys, html, urllib.request, urllib.parse

n, motif = 3000, r'(?i)cal|date|termin|agenda|sched|book|kurs|course|data'
for u in sys.argv[1:]:
    if u.startswith('-n='):
        n = int(u[3:]); continue
    if u.startswith('-l='):
        motif = u[3:]; continue
    print('=====', u)
    try:
        s = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read().decode('utf8', 'replace')
    except Exception as x:
        print(x); continue
    liens = sorted({urllib.parse.urljoin(u, a) for a in re.findall(r'(?:href|src)="([^"#]+)"', s)})
    print([a for a in liens if re.search(motif, a) and not re.search(r'\.(css|js|png|jpe?g|svg|woff2?|webp)\b|wp-json', a)][:40])
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', s)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    print(len(t), t[:n])
