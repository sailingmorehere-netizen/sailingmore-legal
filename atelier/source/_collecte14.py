"""Lecture seule (GET) des pages des offres sans date ; liste les indices de dates à venir."""
import json, re, html, os, hashlib, urllib.request, collections, urllib.parse
from concurrent.futures import ThreadPoolExecutor

C = 'tmp_n14'
os.makedirs(C, exist_ok=True)
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
M = [e for e in d['offres'] if not e.get('debut') and not e.get('hors_offre')]
liens = sorted({e['lien'] for e in M if e.get('lien')})


def brut(u):
    p = os.path.join(C, hashlib.sha1(u.encode()).hexdigest())
    if os.path.exists(p):
        return open(p, encoding='utf-8').read()
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15)
        s = r.read(3000000).decode('utf8', 'replace')
    except Exception as x:
        s = 'ERREUR ' + str(x)
    open(p, 'w', encoding='utf-8').write(s)
    return s


with ThreadPoolExecutor(12) as ex:
    P = dict(zip(liens, ex.map(brut, liens)))

MOIS = (r'(?:jan|feb|fév|fev|mar|mär|apr|avr|abr|may|mai|mag|maj|mei|jun|jui|giu|jul|lug|aug|ago|aoû|sep|set|oct|okt|ott|'
        r'nov|dec|dez|déc|dic|ene)[a-zéûä]{0,9}\.?')
DATE = re.compile(r'(?i)(?:\b\d{1,2}[./]\s?\d{1,2}[./]\s?202[67]\b|\b202[67]-\d\d-\d\d\b|'
                  r'\b\d{1,2}(?:st|nd|rd|th|\.)?\s*(?:de\s)?' + MOIS + r'\s*(?:de\s)?202[67]\b|\b' + MOIS + r'\s\d{1,2},?\s202[67]\b)')
res = collections.defaultdict(list)
for u in liens:
    s = P[u]
    ld = re.findall(r'"startDate"\s*:\s*"([^"]+)"(?:[^{}]{0,200}?"endDate"\s*:\s*"([^"]+)")?', s)
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', s)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    ms = list(DATE.finditer(t))
    res[urllib.parse.urlparse(u).netloc].append((u, s[:60] if s.startswith('ERREUR') else '', ld, ms, t))
import sys
for h, L in sorted(res.items(), key=lambda x: -len(x[1])):
    if len(sys.argv) > 1 and not any(a in h for a in sys.argv[1:]):
        continue
    err = collections.Counter(x[1] for x in L if x[1])
    avec = [x for x in L if x[2] or x[3]]
    print('##', h, 'pages', len(L), 'avec dates', len(avec), dict(err))
    if len(sys.argv) > 1:
        for u, _, ld, ms, t in avec:
            print(' ', u, [e['titre'][:60] for e in M if e['lien'] == u][:6])
            if ld:
                print('   LD', ld[:5])
            for m in ms[:6]:
                print('   -', t[max(0, m.start() - 70):m.end() + 40])
