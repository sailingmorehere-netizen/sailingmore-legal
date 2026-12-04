import re
from pathlib import Path
def t(i): return Path(f'cache/t16/{i}.txt').read_text()
def autour(i, motif, av=500, ap=300, n=4):
    x = t(i); print('\n=====', i, motif)
    for m in list(re.finditer(motif, x))[:n]: print('  >>', x[max(0, m.start()-av):m.start()+ap])
autour(222, 'Course options', 900, 500, 2)
autour(222, r'Instructor[^£]{0,120}£', 100, 200, 5)
autour(255, '£150', 700, 400, 1)
autour(284, r'€ 3195', 1500, 500, 1)
autour(278, '2500 euro', 700, 400, 1)
autour(519, '220 €', 2200, 100, 1)
autour(862, 'Cena kurzu VMP', 900, 600, 1)
autour(887, 'TARIF SCOALA', 900, 500, 1)
