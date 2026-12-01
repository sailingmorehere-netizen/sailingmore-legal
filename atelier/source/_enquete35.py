"""Enquête tâche 35, lecture seule : qu'est-ce qui a écrit la base à 645 offres le 01/12 à 05:35:03 UTC ?"""
import json, os, datetime as dt
U = dt.timezone.utc
P = 'projets/sailingmore/'
for f in ('stages.json', 'stages.json.bak-avant-restauration-34', 'stages.json.bak-avant-39',
          'stages.json.bak-avant-41', 'stages.json.bak-avant-regate-25', 'stages-ajout-2026-11-28.json',
          'stages-ajout-disciplines-2026-11-29.json'):
    brut = open(P + f, 'rb').read()
    d = json.loads(brut)
    o = d.get('offres', [])
    st = os.stat(P + f)
    print(f, len(o), 'offres', brut.count(b'\n'), 'lignes', 'cles', [k for k in d if k != 'offres'], 'maj', d.get('maj'),
          'sans lieu', sum(not x.get('lieu') for x in o), 'verifie max', max((x.get('verifie') or '' for x in o), default=''),
          'ctime', dt.datetime.fromtimestamp(st.st_ctime, U).strftime('%d %H:%M:%S'), 'uid', st.st_uid)
    print('   champs', sorted({k for x in o for k in x}))
print('--- fichiers modifiés le 01/12 entre 05:20 et 06:30 UTC')
a = dt.datetime(2026, 12, 1, 5, 20, tzinfo=U).timestamp(); b = dt.datetime(2026, 12, 1, 6, 30, tzinfo=U).timestamp()
r = []
for base, dirs, fs in os.walk('.'):
    dirs[:] = [x for x in dirs if x not in ('__pycache__', '.git')]
    for n in fs:
        p = os.path.join(base, n)
        try: m = os.lstat(p).st_mtime
        except OSError: continue
        if a <= m <= b: r.append((m, p))
print(len(r))
for m, p in sorted(r)[:150]:
    print(dt.datetime.fromtimestamp(m, U).strftime('%H:%M:%S'), os.path.getsize(p), p)
