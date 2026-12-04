#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 72 (04/12/2026) : pose `sur_demande` et `sur_demande_src` (phrase citée de la fiche de l'école)
sur les offres sans date dont la page le dit. Chaque offre est désignée par son rang, son école et la
phrase ; aucune date n'est écrite. `--verifier` relit les pages en ligne et exige la phrase mot pour mot.

    python3 scripts/stages_sur_demande_72.py             # écrit
    python3 scripts/stages_sur_demande_72.py --verifier  # contre les textes relevés dans cache/t72pages/
"""
import hashlib
import json
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(RACINE, 'projets/sailingmore/stages.json')

SS = "Courses available year-round"
SV = "Available: Year Round"
UT = "No course dates are scheduled yet. Please get in touch and we'll arrange a date that suits you."
WEBER = "Die Teilnehmer können die Termine telefonisch vereinbaren oder über die Online Buchung individuell wählen."

RELEVE = [
    *[(i, "Seven Seas School of Yachting", SS) for i in (26, 29, 30, 34, 36, 38, 39, 44)],
    *[(i, "Sailing Virgins", SV) for i in (648, 649, 650, 651)],
    *[(i, "Urban Truant", UT) for i in (527, 528, 530, 539, 571, 632)],
    (442, "Urban Truant", "We run exams on demand at Hamble Point Marina and will accommodate your preferred dates where possible."),
    (232, "Solent Boat Training", "We will also run most courses on any date for groups of 2 or more."),
    (241, "Solent Boat Training", "Most of our courses are offered year-round subject to demand"),
    (356, "Ultra Sailing", "There are no set dates for this program, as it can be customized to meet your family’s needs and availability."),
    (357, "Ultra Sailing", "If you do not find your term here, feel free to send a LAST MINUTE request with number of people, duration, preferred dates"),
    (296, "Tip Top Sailing", "Andere data zijn op aanvraag ook mogelijk"),
    (448, "Zeilschool iSail", "6 lessen van 2 uur — flexibel ingepland in overleg"),
    (391, "Segelschule Weber", WEBER),
    (393, "Segelschule Weber", WEBER),
    (392, "Segelschule Weber", "individuelle Terminvereinbarung"),
    (398, "Segelschule Weber", "Termine individuell buchbar."),
    (461, "Lagoo Segelschule Zürich", "Flexible Termine: Trainingszeiten nach deinen Wünschen"),
    (424, "Lagoo Segelschule Zürich", "Jederzeit verfügbar – Online lernen nach deinem Tempo"),
    (505, "Segelschule Grosse Freiheit", "Die Praxis-Termine sucht Ihr Euch später individuell nach Euren Wünschen und Möglichkeiten in unserer Online-Segeltafel heraus."),
    (188, "Segelschule Rückenwind", "Zeiten nach Vereinbarung."),
    (507, "Seafarer Sailing", "Access to the online course for a period of 6 months, so you can study whenever it suits you"),
    (524, "Seafarer Sailing", "Access to the online course for a period of 6 months, so you can study whenever it suits you"),
    (856, "NYS – Škola jachtingu", "obdarovaný si termín vyberie sám, keď mu to vyhovuje"),
    (525, "Sailway", "Esta actividad está disponible todo el año."),
    (552, "Soleil Scuola Nautica", "Prossimi Corsi – Da 4 a 6 partecipanti / Su richiesta"),
    (952, "seaschool.de", "TeRMINe / auf Anfrage"),
    (863, "Prenájom lodí (prenajom-lodi.sk)", "Dalšie termíny po dohovore."),
]


def plat(s):
    # « / » sépare deux lignes de la page dans les citations ; la casse suit la page
    return re.sub(r'\s+', ' ', s.replace(' / ', ' ')).strip()


def main():
    d = json.load(open(F, encoding='utf-8'))
    offres = d['offres']
    manques = []
    for i, ecole, phrase in RELEVE:
        o = offres[i]
        assert o['ecole'] == ecole and not o.get('debut') and not o.get('hors_offre') and not o.get('info'), (i, o['ecole'], o['titre'])
        if '--verifier' in sys.argv:
            f = os.path.join(RACINE, 'cache/t72pages', hashlib.md5(o['lien'].encode()).hexdigest() + '.txt')
            texte = plat(open(f, encoding='utf-8').read().replace('\n', ' '))
            if plat(phrase) not in texte:
                manques.append((i, ecole, phrase))
        else:
            o['sur_demande'] = True
            o['sur_demande_src'] = phrase
    if '--verifier' in sys.argv:
        print(f'{len(RELEVE)} phrases, {len(manques)} introuvable(s)')
        for m in manques:
            print(m)
        return 1 if manques else 0
    brut = open(F, encoding='utf-8').read()
    with open(F, 'w', encoding='utf-8') as s:
        json.dump(d, s, ensure_ascii=False, indent=1)
        if brut.endswith('\n'):
            s.write('\n')
    print(f'{len(RELEVE)} offres marquées sur demande')
    return 0


sys.exit(main())
