"""GET seulement. Range les textes dans cache/t52/ et affiche les phrases qui parlent de durée.
Usage : _lire52.py <debut> <fin>   (rangs dans la liste des pages sans durée)"""
import json, re, sys, html, hashlib, pathlib, urllib.request
from concurrent.futures import ThreadPoolExecutor

R = pathlib.Path(__file__).resolve().parent.parent
C = R / 'cache/t52'
C.mkdir(parents=True, exist_ok=True)
L = json.load(open(R / 'projets/sailingmore/stages.json', encoding='utf-8'))['offres']
v = [(i, e) for i, e in enumerate(L) if e.get('duree_jours') in (None, '') and not e.get('info') and not e.get('hors_offre')]
pages = {}
for i, e in v:
    pages.setdefault(e['lien'], []).append(i)


def lire(u):
    f = C / (hashlib.md5(u.encode()).hexdigest() + '.txt')
    if f.exists():
        return f.read_text(encoding='utf-8')
    try:
        t = urllib.request.urlopen(u, timeout=20).read().decode('utf-8', 'ignore')
    except Exception as x:
        return 'ERREUR ' + str(x)[:60]
    t = re.sub(r'(?s)<(script|style|nav|svg)\b.*?</\1>', ' ', t)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    f.write_text(t, encoding='utf-8')
    return t


N = r'(?:\d{1,2}|one|two|three|four|five|six|seven|ein(?:en)?|zwei|drei|vier|fünf|un|uno|due|tre|quattro|cinque|sei|dos|tres|cinco|een|twee|drie|vijf)'
U = r'(?:days?\b|day\b|tage?n?\b|tägig\w*|giorn\w+|giornat\w+|días?\b|dias?\b|dagen\b|dag\b|dagars|jours?\b|journées?|diwrnod|zile\b|nap\w*|dni\b|dan\w{0,2}\b|dňov|дни|weekends?\b|wochenenden?|fine settimana|fines? de semana|päivä\w*|week\b|weeks\b|settiman\w+)'
M = re.compile(r'(?i)(?:\b' + N + r'[\s-]*(?:full |ganze[rn]? |intensive )?' + U + r'|\b(?:duration|dauer|durata|duración|duur|trajanje|kesto)\b|\d-?tägig\w*)')
liste = list(pages)[int(sys.argv[1]):int(sys.argv[2])]
with ThreadPoolExecutor(8) as ex:
    textes = list(ex.map(lire, liste))
print(len(pages), 'pages')
for u, t in zip(liste, textes):
    print('\n##', ' ; '.join(f'{i}={L[i]["titre"][:50]}' for i in pages[u]))
    if t.startswith('ERREUR'):
        print(t)
        continue
    fin, n = -1, 0
    for m in M.finditer(t):
        if m.start() < fin:
            continue
        fin = m.end() + 70
        print('  -', t[max(0, m.start() - 60):fin])
        n += 1
        if n == 5:
            break
