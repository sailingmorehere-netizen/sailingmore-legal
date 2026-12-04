"""Lecture seule (GET) des pages des offres sans prix ; liste les montants affichés."""
import json, re, html, urllib.request, concurrent.futures as cf
from pathlib import Path

d = json.load(open('projets/sailingmore/stages.json'))
M = [(i, o) for i, o in enumerate(d['offres']) if o.get('prix_eur') in (None, '', 0)]
cache = Path('cache/t16'); cache.mkdir(parents=True, exist_ok=True)
MONTANT = re.compile(r'(?:€|£|\$|CHF|EUR|GBP|HUF|RON|Ft\b|lei\b)\s?\d[\d.,  ]*|\d[\d.,  ]*(?:,-)?\s?(?:€|£|CHF|EUR|GBP|HUF|RON|Ft\b|lei\b|euro\b)', re.I)

def lire(io):
    i, o = io
    f = cache / f'{i}.html'
    if not f.exists():
        try:
            r = urllib.request.urlopen(urllib.request.Request(o['lien'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=25)
            f.write_bytes(r.read())
        except Exception as e:
            return i, o, f'ERREUR {e}', []
    b = f.read_bytes()
    t = b.decode('utf-8', 'replace')
    if t.count('�') > 20: t = b.decode('latin-1')
    t = re.sub(r'(?is)<(script|style|svg)\b.*?</\1>', ' ', t)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    f.with_suffix('.txt').write_text(t)
    vus = [t[max(0, m.start()-70):m.end()+30] for m in MONTANT.finditer(t)]
    return i, o, f'{len(t)}c', vus

with cf.ThreadPoolExecutor(8) as ex:
    R = list(ex.map(lire, M))
with open('cache/t16/montants.txt', 'w') as out:
    for i, o, etat, vus in R:
        if vus or etat.startswith('ERR'):
            out.write(f"\n## {i} {o['ecole']} | {o['titre'][:60]} | {o['lien']} | h{int(bool(o.get('hors_offre')))} {etat} n={len(vus)}\n")
            for v in vus[:8]: out.write('  - ' + v + '\n')
print(len(R), 'avec montant', sum(1 for r in R if r[3]), 'erreurs', sum(1 for r in R if r[2].startswith('ERR')))
