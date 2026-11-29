"""Relit les pages dont le corps en cache est vide/court (passe 39). Lecture seule (GET)."""
import json, re, html, subprocess, collections, concurrent.futures as cf
L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
C = 'scripts/_niveau58_corps.json'
corps = json.load(open(C))
cnt = collections.Counter(e.get('lien') for e in L)
urls = sorted({e['lien'] for e in L if not e.get('niveau') and not e.get('hors_offre') and e.get('lien')
               and len(corps.get(e['lien']) or '') < 1500})
print(len(urls), 'pages courtes')
def tex(u):
    try:
        r = subprocess.run(['curl', '-sL', '--max-time', '25', '-A', 'Mozilla/5.0 (X11; Linux x86_64) Firefox/120.0',
                            '-H', 'Accept-Language: en,fr;q=0.8', u], capture_output=True, timeout=35)
        b = r.stdout.decode('utf-8', 'ignore')
    except Exception:
        return None
    b = re.sub(r'(?is)<(script|style|nav|header|footer|noscript)\b.*?</\1>', ' ', b)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', b)))[:40000]
with cf.ThreadPoolExecutor(8) as ex:
    for u, t in zip(urls, ex.map(tex, urls)):
        if t and len(t) > len(corps.get(u) or ''):
            corps[u] = t
json.dump(corps, open('scripts/_niveau39_corps.json', 'w'), ensure_ascii=False)
for u in urls:
    print(len(corps.get(u) or ''), u)
