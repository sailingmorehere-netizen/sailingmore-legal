#!/usr/bin/env python3
"""Remplit duree_jours dans stages.json depuis duree_texte, seulement si explicite.
Usage : stages_duree_jours.py [--ecrire]"""
import json, os, re, sys, collections

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'stages.json')
d = json.load(open(P, encoding='utf-8'))
L = d if isinstance(d, list) else max([v for v in d.values() if isinstance(v, list)], key=len)

N = r'(\d{1,2})'
REG = [
    (re.compile(r'\bweek-?\s?end\b|\bwochenende\b|\bfin de semana\b|\bfine settimana\b|\bweekend\b', re.I), 2),
    (re.compile(N + r'\s*(?:-|–|à|to|bis)?\s*(?:\d{1,2}\s*)?(?:days?|jours?|tage?n?|tagen|giorni|d[ií]as|dias|dni)\b', re.I), None),
    (re.compile(N + r'\s*(?:pv|pers\.? ?vers|jours? de navigation)\b', re.I), None),
    (re.compile(N + r'\s*(?:nights?|nuits?|n[aä]chte|notti|noches|noites)\b', re.I), None),
]


def duree(t):
    t = (t or '').strip()
    if not t or re.search(r'\d\s*(?:-|–|à|to|bis)\s*\d', t) and not re.search(r'days?|jours?', t, re.I):
        return None
    if re.search(r'\d\s*(?:-|–|à|to|bis)\s*\d{1,2}\s*(?:days?|jours?|tage|giorni|d[ií]as|dias|dni)', t, re.I):
        return None  # fourchette ambiguë
    for r, v in REG:
        m = r.search(t)
        if m:
            if v:
                return v
            n = int(m.group(1))
            if 'nuit' in r.pattern and 'nights' in r.pattern:
                n += 1
            return n if 1 <= n <= 60 else None
    return None


vide = [e for e in L if e.get('duree_jours') in (None, '', [])]
f = 0
for e in vide:
    v = duree(e.get('duree_texte'))
    if v:
        e['duree_jours'] = v
        f += 1
print('sans duree_jours:', len(vide), 'remplis:', f, 'restent:', len(vide) - f)
if '--ecrire' in sys.argv:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
else:
    c = collections.Counter(e.get('duree_texte') for e in vide if not duree(e.get('duree_texte')))
    print(c.most_common(25))
