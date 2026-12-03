#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Coupe l'habillage des titres de stages (tâche 84) dans la base et dans les listes à clé lien + titre.

    python3 scripts/nettoie_titres_stages_84.py           # écrit, rejouable
    python3 scripts/nettoie_titres_stages_84.py --voir    # n'écrit rien

La règle de coupe vit dans scripts/stages_releve.py (couper_habillage) : une seule source."""
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, ICI)
from stages_releve import couper_habillage, TITRE_PAR_LIEN, MOTIF_DE_BIRD  # noqa: E402
import stages_niveaux  # noqa: E402
from stages_page import non_stage, _HORS_UNE  # noqa: E402

BASE = os.path.join(RACINE, 'projets/sailingmore/stages.json')
LISTES = [os.path.join(ICI, n) for n in ('stages_restaure_74.json', 'stages_duree_relevee_61.json')]


def reecrit(chemin, remplacements):
    """Remplace le titre dans le seul bloc qui porte le couple lien + titre : la mise en forme reste."""
    brut = open(chemin, encoding='utf-8').read()
    n = 0

    def bloc(m):
        nonlocal n
        o = json.loads(m.group(0))
        cle = (o.get('lien'), o.get('titre'))
        if cle not in remplacements:
            return m.group(0)
        for ascii_ in (False, True):
            motif = r'("titre":\s*)' + re.escape(json.dumps(cle[1], ensure_ascii=ascii_))
            texte, k = re.subn(motif, lambda x: x.group(1) + json.dumps(remplacements[cle], ensure_ascii=ascii_), m.group(0))
            if k:
                n += k
                return texte
        raise SystemExit('titre introuvable dans son bloc : %s' % cle[1])

    # objets les plus internes : une offre ou un relevé n'en contient pas d'autre portant « lien »
    brut = re.sub(r'\{(?:[^{}"]|"(?:[^"\\]|\\.)*")*\}', bloc, brut)
    json.loads(brut)
    if n and '--voir' not in sys.argv:
        open(chemin, 'w', encoding='utf-8').write(brut)
    return n


def main():
    base = json.load(open(BASE, encoding='utf-8'))
    paires = {}
    for o in base['offres']:
        neuf = couper_habillage(o['titre'], o['lien'])
        # seules les offres aux titres visés : les autres espaces ou titres ne sont pas touchés
        if neuf != ' '.join(o['titre'].split()):
            paires[(o['lien'], o['titre'])] = (neuf, o)
    for (lien, ancien), (neuf, o) in paires.items():
        print(f'{ancien}\n  -> {neuf}')
        avant, apres = stages_niveaux.classer(ancien), stages_niveaux.classer(neuf)
        if avant != apres:
            print('  classement lu dans le titre :', avant, '->', apres)
        for nom, f in (('non_stage', lambda t: non_stage(t, o.get('prix'))),
                       ('hors_une', lambda t: bool(_HORS_UNE.search(t)))):
            if f(ancien) != f(neuf):
                print(f'  {nom} :', f(ancien), '->', f(neuf))
        print('  champs vides :', [c for c in ('niveau', 'duree_jours', 'debut', 'fin') if o.get(c) in (None, '')],
              '| prix en base', o.get('prix'), o.get('devise'))
    remplacements = {cle: neuf for cle, (neuf, _) in paires.items()}
    print('titres à changer :', len(paires))
    for chemin in [BASE] + LISTES:
        print(os.path.relpath(chemin, RACINE), ':', reecrit(chemin, remplacements), 'titre(s)')
    drapeaux()
    return 0


def drapeaux():
    """Les deux pages De Bird n'étaient masquées que par leur slogan : une fois renommées, hors_offre."""
    brut = open(BASE, encoding='utf-8').read()
    n = 0
    for lien in TITRE_PAR_LIEN:
        i = brut.index(json.dumps(lien))
        debut, fin = brut.rindex('{', 0, i), brut.index('}', i)
        bloc = brut[debut:fin]
        if '"hors_offre"' in bloc:
            continue
        sep = bloc[bloc.rindex(',') + 1:bloc.index('"', bloc.rindex(',') + 1)] if '\n' in bloc else ''
        ajout = ',%s"hors_offre": true,%s"hors_offre_motif": %s' % (sep, sep, json.dumps(MOTIF_DE_BIRD, ensure_ascii=False))
        corps = bloc.rstrip()
        brut = brut[:debut] + corps + ajout + bloc[len(corps):] + brut[fin:]
        n += 1
    json.loads(brut)
    if n and '--voir' not in sys.argv:
        open(BASE, 'w', encoding='utf-8').write(brut)
    print('pages De Bird passées hors_offre :', n)


sys.exit(main())
