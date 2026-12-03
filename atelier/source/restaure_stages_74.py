#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Repose les relevés de stages (dates, durées, lieux) que la base a perdus (inspection, tâche 74).

    python3 scripts/restaure_stages_74.py             # écrit dans les champs vides, rejouable
    python3 scripts/restaure_stages_74.py --verifie   # 0 = rien de ce qui reste attendu n'est vide

La liste est dans scripts/stages_restaure_74.json (clé : lien + titre). Une offre passée `hors_offre`,
disparue, ou une session commencée avant aujourd'hui n'est plus attendue."""
import datetime
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(ICI), 'projets/sailingmore/stages.json')


def main():
    brut = open(F, encoding='utf-8').read()
    base = json.loads(brut)
    idx = {}
    for o in base['offres']:
        idx.setdefault((o.get('lien'), o.get('titre')), o)
    releve = json.load(open(os.path.join(ICI, 'stages_restaure_74.json'), encoding='utf-8'))
    jour = datetime.date.today().isoformat()
    passees = {(c['lien'], c['titre']) for c in releve if c['champ'] == 'debut' and c['valeur'] < jour}
    manque = []
    for c in releve:
        cle = (c['lien'], c['titre'])
        o = idx.get(cle)
        if o is None or (o.get('hors_offre') and c['champ'] != 'lieu') or o.get(c['champ']) not in (None, ''):
            continue
        if c['champ'] in ('debut', 'fin') and cle in passees:
            continue
        manque.append((o, c))
    if '--verifie' in sys.argv:
        print('relevés de stages encore absents :', len(manque), '/', len(releve), 'dans', F)
        return 1 if manque else 0
    sauve = os.path.join(os.path.dirname(ICI), 'cache/stages.avant-t74.json')
    if manque and not os.path.exists(sauve):
        os.makedirs(os.path.dirname(sauve), exist_ok=True)
        open(sauve, 'w', encoding='utf-8').write(brut)
    for o, c in manque:
        o[c['champ']] = c['valeur']
        if c['champ'] == 'duree_jours':
            o['duree_src'] = c['src']
        elif c['champ'] == 'lieu':
            o['lieu_src'] = c['src']
    lignes = brut.split('\n')
    indent = len(lignes[1]) - len(lignes[1].lstrip()) if len(lignes) > 2 else None
    texte = json.dumps(base, ensure_ascii=False, indent=indent,
                       separators=None if indent is not None else (',', ':'))
    open(F, 'w', encoding='utf-8').write(texte + ('\n' if brut.endswith('\n') else ''))
    actives = [o for o in base['offres'] if not o.get('hors_offre')]
    print('champs reposés :', len(manque))
    for ch in ('debut', 'fin', 'duree_jours', 'lieu', 'niveau', 'prix_eur'):
        print(ch, 'vide', sum(o.get(ch) in (None, '') for o in actives), '/', len(actives),
              '| toutes', sum(o.get(ch) in (None, '') for o in base['offres']), '/', len(base['offres']))
    return 0


sys.exit(main())
