#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Remplit `niveau` des épreuves FFVoile de regates.json avec le grade que la FFVoile publie
(regates.ffvoile.fr/api/competitions/<id>/ -> grades[].nom, ex. « Grade 5A »).
Jamais un niveau déduit du nom : pas de grade dans la source = champ laissé vide.
Lecture seule sur le réseau (GET). Cache : cache/ffvoile-grades.json (id -> grade ou "").
Usage : python3 scripts/regates_grades.py [max_requetes]"""
import json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FICHIER = os.path.join(BASE, 'projets/sailingmore/regates.json')
CACHE = os.path.join(BASE, 'cache/ffvoile-grades.json')
ID = re.compile(r'regates\.ffvoile\.fr/competitions/(\d+)')


def lit_grade(cid):
    try:
        req = urllib.request.Request(f'https://regates.ffvoile.fr/api/competitions/{cid}/',
                                     headers={'User-Agent': 'sailingmore-regates/1.0'})
        d = json.load(urllib.request.urlopen(req, timeout=25))
    except Exception:  # noqa: BLE001
        return None  # échec réseau : pas mis en cache, on réessaiera
    return ' / '.join(g.get('nom', '').strip() for g in d.get('grades') or [] if g.get('nom'))


def main():
    limite = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9
    d = json.load(open(FICHIER, encoding='utf-8'))
    L = d['regates']
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
    a_lire = []
    for e in L:
        m = ID.search(e.get('lien') or '')
        if m and not e.get('niveau') and m.group(1) not in cache:
            a_lire.append(m.group(1))
    a_lire = list(dict.fromkeys(a_lire))[:limite]
    with ThreadPoolExecutor(8) as ex:
        for cid, g in zip(a_lire, ex.map(lit_grade, a_lire)):
            if g is not None:
                cache[cid] = g
    json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
    n = 0
    for e in L:
        m = ID.search(e.get('lien') or '')
        if m and not e.get('niveau') and cache.get(m.group(1)):
            e['niveau'] = cache[m.group(1)]
            n += 1
    json.dump(d, open(FICHIER, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(a_lire)} lus, {n} niveaux posés, {sum(1 for e in L if not e.get("niveau"))} sans niveau')


main()
