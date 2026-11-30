"""Pages en cache (tmp_n14) où l'année 2027 est en en-tête de dates sans année."""
import json, re, html, os, hashlib
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
vu = set()
for e in d['offres']:
    u = e['lien']
    p = 'tmp_n14/' + hashlib.sha1(u.encode()).hexdigest()
    if e.get('debut') or e.get('hors_offre') or u in vu or not os.path.exists(p):
        continue
    vu.add(u)
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', open(p, encoding='utf-8').read())
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    m = re.search(r'(?i)(termin\w*|dates?|data|calendar\w*|kalender|schedule|season|kurzov|calendrier|fechas|aikataulu)\W{0,12}(\w+\W{1,3})?2027|2027\W{0,5}(termin\w*|dates|data)', t)
    if m:
        print(u, [x['titre'][:40] for x in d['offres'] if x['lien'] == u and not x.get('debut')][:3])
        print('    ', t[m.start():m.start() + 350])
