"""Tâche 51 (reprise) : lit (GET) les pages des offres affichées sans niveau, montre les passages sur le niveau."""
import json, re, html, urllib.request
from concurrent.futures import ThreadPoolExecutor

l = json.load(open('projets/sailingmore/stages.json'))['offres']
m = [(i, e) for i, e in enumerate(l) if not e.get('niveau') and not e.get('hors_offre') and not e.get('info')]
MOTS = re.compile(
    r"beginner|experience[d ]|no experience|previous|prior|pre-?requisite|all levels|all abilities|intermediate|advanced|improver|"
    r"anf[äa]nger|einsteiger|vorkenntnis|fortgeschritt|erfahr|voraussetz|beginnend|ervaring|gevorderd|niveau|"
    r"principiant|esperienza|livell|requisit|principiante|experiencia|nivel|d[ée]butant|"
    r"dechreuwr|začet|izkušn|kezd[őo]|tapasztal|[îi]ncep[ăa]tor|experien[tț]|pocz[ąa]tk|zaawans|poziom|nyb[öo]rj|f[öo]rkunskap|forts[äa]tt|begynd|[øo]vede|erfaring", re.I)


def lit(x):
    i, e = x
    try:
        r = urllib.request.urlopen(urllib.request.Request(e['lien'], headers={'User-Agent': 'Mozilla/5.0 (lecture)'}), timeout=20)
        h = r.read(1500000).decode('utf-8', 'replace')
    except Exception as ex:
        return i, e, 'ERR ' + str(ex)[:60], []
    h = re.sub(r'(?is)<(script|style|nav|footer|header|select|noscript)\b.*?</\1>', ' ', h)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'(?s)<[^>]+>', ' ', h)))
    bouts, fin = [], -1
    for k in MOTS.finditer(t):
        if k.start() > fin:
            bouts.append(t[max(0, k.start() - 90):k.end() + 110])
            fin = k.end() + 110
    return i, e, f'OK {len(t)}', bouts[:6]


with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(lit, m))
with open('scripts/_t51b_pages.txt', 'w', encoding='utf-8') as f:
    for i, e, st, b in res:
        f.write(f"\n### {i} {e['ecole']} ~ {e['titre'][:80]} ~ {st}\n")
        for s in b:
            f.write('  - ' + s + '\n')
print(len(res), sum(r[2].startswith('ERR') for r in res))
