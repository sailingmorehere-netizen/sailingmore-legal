#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 39 : 14 niveaux relevés le 03/12/2026 sur la page même de l'offre (`lien`).
Chaque ligne porte la phrase lue ; rien n'est écrit si le lien ou le titre ne concordent pas."""
import json, os, shutil

ICI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(ICI, '..', 'projets', 'sailingmore', 'stages.json')
SAUVE = os.path.join(ICI, '..', 'cache', 'stages.avant-39.json')

# (fin du lien, début du titre, niveau, phrase lue sur la page)
POSES = [
    ('dechreuwr-5-diwrnod/', 'Darganfod Caiacio Môr – Cyflwyniad Cyffredinol', 'debutant', 'Lefel: Dechreuwr'),
    ('darganfod-caiacio-mor-cyflwyniad-sylfaenol-2-ddiwrnod/', 'Darganfod', 'debutant', 'Lefel: Dechreuwr'),
    ('gwella-dilyniad', 'Gwella Eich Caiacio', 'intermediaire', 'Lefel: Gwella'),
    ('progress-your-sea-kayaking-basic-progression-improver-2-days-cy/', 'Datblygu', 'intermediaire', 'Lefel: Gwella'),
    ('rya-youth-windsurfing-stage-2-2-days-cy/', 'Gwyntsyrffio', 'intermediaire', 'Lefel: Gwella'),
    ('icc-assessment-%2F-training', 'RYA ICC', 'intermediaire', 'Required experience: Knowledge and practical ability equivalent to Day Skipper standard.'),
    ('manoeuvre-under-power-course/', 'Manoeuvre Under Power', 'intermediaire', 'Aimed at sailors with skippering experience looking to sharpen their skills'),
    ('escuela-de-invierno-del-club-nautic-portitxol/', 'La vela no termina', 'tous_niveaux', 'no es necesario haber navegado antes […] para aquellos que ya han realizado algún curso'),
    ('xss.se/segelskola', 'Kappseglingskurs', 'intermediaire', 'Vänder sig till: Dig som tagit silvermärke och känner att du vill utvecklas ännu mer'),
    ('kappseglingsskola-fortsattning-j70-ht26', 'Kappseglingsskola fortsättning', 'intermediaire', 'Kappseglingsskola Fortsättning J70'),
    ('segelschule-ueberlingen.de/sks-kurse/', 'SKS', 'intermediaire', 'Der SbF-See muss für die Teilnahme an dem Kurs vorhanden sein.'),
    ('yachtsegeln/sport-see-schiffer-schein-sss/', 'Sport-See-Schiffer', 'confirme', 'Dieser Kurs setzt voraus, dass […] Wissen vom SBF See noch sehr gut parat […] oder der SKS bereits vorhanden ist.'),
    ('cwo-jachtzeilen-non-tidal/', 'CWO jachtzeilen', 'tous_niveaux', 'Jachtzeilen niveau I (geen of weinig zeilervaring), II et III sur la même page'),
    ('vitorlastanfolyam.holovits.hu/balaton/', 'Kombinált gyakorlati', 'debutant', 'Kezdő vitorlás tanfolyam'),
]


def main():
    d = json.load(open(BASE, encoding='utf-8'))
    L = d['offres']
    choix = []
    for fin, titre, niveau, phrase in POSES:
        if fin == 'gwella-dilyniad':
            fin = 'gwella-eich-caiacio-mor-dilyniad-cyffredinol-gwella-5-diwrnod/'
        c = [e for e in L if (e.get('lien') or '').endswith(fin) and (e.get('titre') or '').startswith(titre)
             and not (e.get('hors_offre') or e.get('info'))]
        assert len(c) == 1, (fin, len(c))
        choix.append((c[0], niveau, phrase))
    a_poser = [x for x in choix if not x[0].get('niveau')]
    if a_poser and not os.path.exists(SAUVE):
        shutil.copy(BASE, SAUVE)
    for e, niveau, phrase in a_poser:
        e['niveau'], e['niveau_src'] = niveau, 'page'
        print(niveau, '|', e['titre'][:50], '|', phrase, '|', e['lien'])
    brut = open(BASE, encoding='utf-8').read()
    indent = None
    if brut.startswith('{\n'):
        indent = len(brut.split('\n')[1]) - len(brut.split('\n')[1].lstrip(' '))
    if a_poser:
        with open(BASE, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=indent)
            if brut.endswith('\n'):
                f.write('\n')
    print(len(a_poser), 'posés')


main()
