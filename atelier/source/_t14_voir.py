"""Affiche, depuis le cache de la sonde, le contexte des dates à venir des offres dont le lien contient un des motifs."""
import json, re, sys
C = json.load(open('scripts/_t14_cache.json'))
d = json.load(open('projets/sailingmore/stages.json'))
for e in d['offres']:
    if e.get('debut') or e.get('hors_offre') or not any(a in e['lien'] for a in sys.argv[1:]):
        continue
    v, err = C.get(e['lien'], (None, 'absent'))
    print('##', e['ecole_slug'], '|', e['titre'], '|', e.get('duree_jours'), '|', e['lien'])
    if not v: continue
    t = v['texte']; fin = -1; n = 0
    for m in re.finditer(r'2027|(?:dicembre|december|Dezember|Dec(?:ember)?|december) 2026|\d\d[./]12[./](?:20)?26', t):
        if m.start() < fin: continue
        fin = m.end() + 120; n += 1
        print('   …', t[max(0, m.start() - 130):fin])
        if n >= 5: break
