"""Tâche 35, lecture seule : quels fichiers ont été posés par une recopie (ctime très après mtime) ?"""
import os, datetime as dt, collections
U = dt.timezone.utc
h = lambda t: dt.datetime.fromtimestamp(t, U).strftime('%d/%m %H:%M:%S')
for rel in ('projets/sailingmore', 'projets/sailingmore/site', 'scripts'):
    c = collections.defaultdict(list)
    for e in os.scandir(rel):
        if e.is_file():
            s = e.stat()
            if s.st_ctime >= dt.datetime(2026, 12, 1, 5, 0, tzinfo=U).timestamp():
                c[h(s.st_ctime)[:-1]].append((e.name, h(s.st_mtime)))
    print('==', rel)
    for k in sorted(c):
        print(k + 'x', len(c[k]), sorted(c[k])[:8])
for p in ('projets/sailingmore/stages.json', 'projets/sailingmore/regates.json', 'projets/sailingmore/ecoles.json', 'scripts/stages_page.py', 'scripts/accueil_site.py'):
    s = os.stat(p); print(p, 'mtime', h(s.st_mtime), 'ctime', h(s.st_ctime))
a = open('projets/sailingmore/stages.json', 'rb').read()
print('identique au clone', a == open('_t26_clone/projets/sailingmore/stages.json', 'rb').read())
