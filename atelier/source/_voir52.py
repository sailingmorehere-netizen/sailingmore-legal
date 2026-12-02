"""Montre le contexte autour d'un motif dans les textes déjà lus (cache/t52)."""
import json, re, hashlib, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
L = json.load(open(R / 'projets/sailingmore/stages.json', encoding='utf-8'))['offres']
Q = [(75, r'Ampliación Vela'), (80, r'durata|lezioni'), (89, r'Herfstvakantie'), (127, r'week'), (489, r'SKS'),
     (552, r'giornate|Giorni'), (637, r'jours'), (834, r'RACE SAILING ACADEMY|BARCOLANA|LONG ISLAND'),
     (839, r'pristajanja|skiper|ODPLUJ|Individualni'), (863, r'4 dňov|Vodca'), (889, r'zile'), (912, r'soirée'),
     (949, r'Termin'), (429, r'hora|Duraci'), (505, r'Uhr'), (828, r'päiv|viikonlop'), (825, r'päiv|viikonlop'), (296, r'uur|dag'),
     (439, r'Dauer'), (142, r'giorn|ore\b'), (138, r'giorn|ore\b'), (156, r'x'), (972, r'tillfäll|måndag'), (430, r'Uhr')]
for i, m in Q:
    f = R / 'cache/t52' / (hashlib.md5(L[i]['lien'].encode()).hexdigest() + '.txt')
    print('\n##', i, L[i]['titre'][:60])
    if not f.exists():
        continue
    t = f.read_text(encoding='utf-8')
    fin, n = -1, 0
    for x in re.finditer('(?i)' + m, t):
        if x.start() < fin:
            continue
        fin = x.end() + 110
        print('  -', t[max(0, x.start() - 90):fin])
        n += 1
        if n == 4:
            break
