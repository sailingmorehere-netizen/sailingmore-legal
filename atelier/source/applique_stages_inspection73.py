#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Durées (et fins de sessions d'un jour) lues le 04/12/2026, inspection tâche 73. Rejouable :
n'écrit que dans les champs vides, et inscrit chaque valeur dans stages_restaure_74.json
pour qu'une base reperdue la retrouve."""
import json
import os

ICI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(ICI), 'projets/sailingmore/stages.json')
R = os.path.join(ICI, 'stages_restaure_74.json')
SEVEN = 'https://7seassailing.com/all-courses/rya-shorebased-courses/'
YACHTER = 'https://www.yachter.sk/charter-kurzy/kapitanske-preukazy-kurzy-prakticky-vycvik-na-slovensku.htm'
# (lien, début du titre, jours, source)
DUREES = [
    (SEVEN + 'rya-day-skipper-shorebased-theory/', 'RYA Day Skipper', 5, 'page : usually delivered as an intensive 5-day programme'),
    (SEVEN + 'rya-coastal-skipper-shorebased-theory/', 'RYA Coastal Skipper', 5, 'page : usually delivered as an intensive 5-day programme'),
    ('https://lagoo.ch/products/segel-einfuehrungs-schnupperkurs-halbtageskurs', 'Einführungs-', 1, 'page : Blockkurs an 1/2 Tag'),
    (YACHTER, 'Praktický výcvik na plachetnici Seascape', 1, 'relevé de l\'offre : 4 hodiny (une séance)'),
    (YACHTER, 'Praktický výcvik na námornej', 1, 'relevé de l\'offre : 5 hodín (une séance)'),
    (YACHTER, 'Praktický výcvik + skúška', 1, 'relevé de l\'offre : 7 hodín (une journée)'),
    ('https://furedyacht.hu/szolgaltatasok/vitorlasoktatas/kezdo-vitorlastanfolyam/', 'Kezdő 2 hétvégés', 6, 'page : 3+3 nap képzés (examen non compté)'),
    ('https://www.saphire.swiss/regattatraining', 'Regattatraining, leçon à deux', 1, 'relevé de l\'offre : leçon d\'environ 2 h 30'),
]


def main():
    brut = open(F, encoding='utf-8').read()
    base = json.loads(brut)
    rbrut = open(R, encoding='utf-8').read()
    releve = json.loads(rbrut)
    connus = {(c['lien'], c['titre'], c['champ']) for c in releve}
    poses = []

    def pose(o, champ, valeur, src):
        if o.get(champ) in (None, ''):
            o[champ] = valeur
            if champ == 'duree_jours':
                o['duree_src'] = src
            poses.append((o['ecole'], o['titre'], champ, valeur))
        if o.get(champ) == valeur and (o['lien'], o['titre'], champ) not in connus:
            releve.append({'lien': o['lien'], 'titre': o['titre'], 'champ': champ, 'valeur': valeur, 'src': src})
            connus.add((o['lien'], o['titre'], champ))

    for lien, debut_titre, jours, src in DUREES:
        for o in base['offres']:
            if o.get('lien') == lien and o['titre'].startswith(debut_titre):
                pose(o, 'duree_jours', jours, src)
    # une session d'un seul jour finit le jour où elle commence
    for o in base['offres']:
        if not o.get('hors_offre') and not o.get('info') and o.get('debut') and o.get('duree_jours') == 1 and not o.get('fin'):
            pose(o, 'fin', o['debut'], 'session d\'un jour : fin = début')

    def ecrire(chemin, ancien, objet):
        lignes = ancien.split('\n')
        indent = len(lignes[1]) - len(lignes[1].lstrip()) if len(lignes) > 2 else None
        t = json.dumps(objet, ensure_ascii=False, indent=indent,
                       separators=None if indent is not None else (',', ':'))
        open(chemin, 'w', encoding='utf-8').write(t + ('\n' if ancien.endswith('\n') else ''))

    ecrire(F, brut, base)
    ecrire(R, rbrut, releve)
    for p in poses:
        print(*p, sep=' | ')
    print('champs posés :', len(poses))
    for ch in ('duree_jours', 'fin'):
        print(ch, 'vide', sum(o.get(ch) in (None, '') for o in base['offres']), '/', len(base['offres']))


main()
