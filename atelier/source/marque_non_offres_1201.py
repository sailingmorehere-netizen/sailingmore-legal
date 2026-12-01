# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Inspection du 01/12/2026 : drapeau hors_offre sur 25 pages de rubrique, catalogue, information ou
location encore affichées comme des stages, lues en ligne ce jour (titre + intertitres). Même règle que
la tâche 36. Rien n'est supprimé ; idempotent.
Usage : marque_non_offres_1201.py          écrit le drapeau
        marque_non_offres_1201.py --verifie  sort 0 si aucune de ces pages n'est affichée"""
import json, os, sys

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'stages.json')
S7 = '7seassailing.com/all-courses/'
AQ = 'www.aquavitesse.nl/zeilschool-zeeland/'
UT = 'urbantruant.co.uk/courses/'
CAT, INFO, LOC = 'rubrique ou catalogue de cours', 'page d’information ou calendrier', 'location de bateau, pas un stage'
# adresse sans « https:// » -> motif
PAGES = {
    S7 + 'rya-shorebased-courses/': CAT, S7 + 'rya-pwc-jet-ski-courses/': CAT,
    AQ + 'zeilles-voor-jeugd/cursussen': CAT, AQ + 'zeilles-volwassenen-les': CAT,
    'www.bhmarine.co.uk/courses': CAT, 'plymsail.co.uk/rya-powerboat-training/': CAT,
    'www.rcmarsc.es/escuela-de-vela': INFO, 'segelschule-rehbach.de/segelkurse/': CAT,
    'sailway.es/categoria-producto/escuela-de-vela-de-crucero-sailing-academy-galicia/': CAT,
    'sailway.es/actividades-de-nuestra-escuela-de-vela-de-invierno-2026/': INFO,
    'segelschule-schluchsee.de/segel-kurse-scheine/': CAT,
    'seafarersailing.co.uk/rya-training-centres/rya-watersports-courses/': CAT,
    'www.soleil-scuola-nautica.it/corsi-patente-nautica/': CAT,
    'tiptopsailing.nl/zeilschool/vaargebied/': INFO, 'tiptopsailing.nl/zeezeilen/': CAT,
    'ultra-sailing.hr/sailing-holidays-croatia/': LOC, 'ultra-sailing.hr/regatta-schedule-croatia/': INFO,
    'ultra-sailing.hr/bareboat-sailing-croatia/': LOC,
    UT + 'theory/': CAT, UT + 'powerboat/': CAT, UT + 'sailing/': CAT, UT + 'motorboat/': CAT,
    'www.zeilschoolup.nl/zeilkampen/bootkeuze': INFO, 'www.debird.nl/bedrijfsuitje-zeilen/': CAT,
}
# Reichenau : reconnue par l'école et la fin d'adresse (index « /kurse/ » à la racine du site)
REICHENAU = ('Segelschule Insel Reichenau', '/kurse/')


def cle(u):
    return (u or '').split('//')[-1]


def motif(o):
    if o.get('ecole') == REICHENAU[0] and cle(o.get('lien')).endswith(REICHENAU[1]) \
            and cle(o.get('lien')).count('/') == 2:
        return CAT
    return PAGES.get(cle(o.get('lien')))


def principal():
    txt = open(F, encoding='utf-8').read()
    d = json.loads(txt)
    vises = [o for o in d['offres'] if motif(o)]
    if '--verifie' in sys.argv:
        reste = [o for o in vises if not o.get('hors_offre')]
        print(f'pages visées : {len(vises)}, encore affichées : {len(reste)}')
        return 0 if len(vises) >= 25 and not reste else 1
    fmt = next(((i, a) for i in (None, 1, 2, 4) for a in (False, True)
                if json.dumps(d, indent=i, ensure_ascii=a) == txt.rstrip('\n')), None)
    if fmt is None:
        sys.exit('format JSON non reproductible, abandon')
    n = 0
    for o in vises:
        if not o.get('hors_offre'):
            o['hors_offre'] = True
            o['hors_offre_motif'] = motif(o) + ' (inspection du 01/12/2026)'
            n += 1
            print(o['ecole'], '|', o['titre'][:60], '|', o.get('prix_eur'))
    open(F, 'w', encoding='utf-8').write(
        json.dumps(d, indent=fmt[0], ensure_ascii=fmt[1]) + ('\n' if txt.endswith('\n') else ''))
    absents = sorted(set(PAGES) - {cle(o.get('lien')) for o in vises})
    print('visées', len(vises), '| marquées', n, '| adresses absentes', absents)
    return 0


sys.exit(principal())
