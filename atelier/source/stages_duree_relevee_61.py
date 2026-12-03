#!/usr/bin/env python3
"""Durées publiées sur la page `lien` de l'offre, relevées à la main le 02/12/2026 (tâche 61).
N'écrit que dans un champ vide ; retrouve l'offre par (lien, titre). `--verifie` : sort 0 si tout est posé."""
import json
import os
import sys

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'projets/sailingmore/stages.json')
# index au moment du relevé : (jours, ce que la page affiche)
RELEVE = {
    44: (1, 'Duration 1 full day'), 74: (2, '16 horas, dos días'), 109: (5, 'vijf zaterdagen'),
    126: (7, 'one week flotilla'), 202: (1, 'jornada completa de 8 horas'), 323: (3, 'three-day course'),
    334: (7, '7 Days'), 338: (2, '2 Days'), 339: (2, 'delivered over two days'),
    346: (12, 'Fast Track Day Skipper 12 days'), 347: (6, 'Coastal Navigator 6 days'),
    348: (6, 'ISPA Coastal Skipper 6 days'), 352: (2, 'Program Duration: 2 days'), 353: (1, 'One-Day Regatta'),
    431: (1, 'Dauer: ein Abend'), 438: (1, 'Tageskurs'), 449: (1, 'Aproximadamente 4 horas'),
    453: (5, 'Semanal de 5 días'), 454: (1, 'Course Duration: 1 Day'), 472: (1, '1 Day'),
    473: (1, 'Duration – 1 day'), 527: (1, 'Duration 1 day'), 528: (1, 'Duration 1 day'),
    530: (1, 'Duration 1 day'), 545: (5, 'Course Duration: 5 days'), 553: (4, '4 Giorni'),
    573: (4, '4 Giorni'), 583: (7, '7 días / 6 noches'), 617: (5, 'Se hace en 5 días'),
    632: (7, '7 days'), 639: (14, 'Mai 2027 | 14 jours'), 648: (7, 'Duration: 7 Days'),
    649: (7, 'Duration: 7 Days'), 650: (7, 'Duration: 7 Days'), 651: (7, 'Duration: 7 Days'),
    652: (25, 'Avril 2027 | 25 jours'), 654: (7, '7 Days sailing'),
}
NIVEAU = {44: ('debutant', 'Level Beginners')}
CLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stages_duree_relevee_61.json')


def main():
    brut = open(F, encoding='utf-8').read()
    base = json.loads(brut)
    offres = base['offres']
    if os.path.exists(CLES):
        cles = json.load(open(CLES, encoding='utf-8'))
    else:
        cles = [{'lien': offres[i]['lien'], 'titre': offres[i]['titre'], 'champ': champ, 'valeur': v, 'src': s}
                for champ, table in (('duree_jours', RELEVE), ('niveau', NIVEAU))
                for i, (v, s) in table.items()]
        json.dump(cles, open(CLES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    verifie = '--verifie' in sys.argv
    ecrits = manque = 0
    for c in cles:
        for o in offres:
            if (o['lien'], o['titre']) != (c['lien'], c['titre']) or o.get(c['champ']) not in (None, ''):
                continue
            manque += 1
            if not verifie:
                o[c['champ']] = c['valeur']
                o[c['champ'].replace('_jours', '') + '_src'] = 'page : ' + c['src']
                ecrits += 1
    if verifie:
        print('champs relevés encore vides :', manque)
        return 1 if manque else 0
    indent = len(brut.split('\n')[1]) - len(brut.split('\n')[1].lstrip()) if '\n' in brut.strip() else None
    texte = json.dumps(base, ensure_ascii=False, indent=indent, separators=None if indent is not None else (',', ':'))
    open(F, 'w', encoding='utf-8').write(texte + ('\n' if brut.endswith('\n') else ''))
    print('champs écrits :', ecrits)
    actives = [o for o in offres if not o.get('hors_offre')]
    for ch in ('duree_jours', 'niveau', 'prix_eur', 'debut', 'fin'):
        print(ch, 'vide', sum(o.get(ch) in (None, '') for o in actives), '/', len(actives),
              '| toutes', sum(o.get(ch) in (None, '') for o in offres), '/', len(offres))
    return 0


sys.exit(main())
