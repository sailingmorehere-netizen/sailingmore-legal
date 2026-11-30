#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Durées relevées le 30/11/2026 sur la page `lien` de chaque offre (inspection 2026-11-27-1256).
Chaque ligne porte la phrase lue. Fourchettes, minimums, pages à plusieurs modules et cours en
heures : laissés vides. N'écrit que dans un champ vide ; rejouable."""
import json, pathlib

F = pathlib.Path(__file__).resolve().parent.parent / 'projets/sailingmore/stages.json'
# (rang dans offres, école (slug), début du titre) -> (jours, phrase de la page)
R = {
    (44, '7seas', 'RYA PWC Proficiency'): (1, 'Duration 1 full day of practical training'),
    (74, 'bluespirit', 'Habilitación Vela'): (2, 'se realizan en dos días'),
    (109, 'ezs', 'Cursus zeilnaaien'): (5, 'Duur: vijf zaterdagen'),
    (275, 'tiptop', 'Flottielje zeilen'): (7, 'duur van een week, van zaterdag tot zaterdag'),
    (307, 'tiptop', 'Reis- en routeplanning'): (1, 'Cursusduur Een dag'),
    (352, 'ultra', 'Professional skipper training'): (2, 'Program Duration: 2 days'),
    (438, 'schluchsee', 'Spi-Segelkurs'): (1, 'als Tageskurs konzipiert'),
    (441, 'schluchsee', 'Traditionssegeln'): (1, 'Ein ganzer Tag (10–17 Uhr)'),
    (454, 'solentboat', 'SBT Powerboat Night Exercises'): (1, 'Course Duration: 1 Day Event'),
    (527, 'urbantruant', 'Own Boat Tuition'): (1, 'Course Details Duration 1 day'),
    (528, 'urbantruant', 'Own Boat Tuition'): (1, 'Course Details Duration 1 day'),
    (530, 'urbantruant', 'Own Boat Tuition'): (1, 'Course Details Duration 1 day'),
    (545, 'solentboat', 'RYA Day Skipper Course Practical'): (5, 'Course Duration: 5 days'),
    (553, 'soleil', 'Corso di Vela Estivo'): (4, 'La durata del corso è di 4 giornate'),
    (617, 'sailway', 'Camino de Santiago por Mar'): (5, 'Se hace en 5 días – 4 noches'),
    (632, 'urbantruant', 'MCA/RYA Yachtmaster'): (7, 'Course Details Duration 7 days'),
}
for rang, titre in ((851, 'Osnovni tečaj jadranja – oktober'), (852, 'Osnovni tečaj jadranja – maj'),
                    (853, 'Nadaljevalni tečaj jadranja – oktober'), (854, 'Nadaljevalni tečaj jadranja – maj')):
    R[(rang, 'north-adriatic-sailing-academy-na-sa', titre)] = (3, 'Trajanje tečaja petek, sobota in nedelja')

brut = F.read_text(encoding='utf-8')
d = json.loads(brut)
n = 0
for (rang, slug, titre), (jours, _phrase) in R.items():
    o = d['offres'][rang]
    if o['ecole_slug'] != slug or not o['titre'].startswith(titre):
        print('IGNORÉE (offre déplacée) :', rang, slug, titre)
        continue
    if o.get('duree_jours') in (None, '') and not o.get('hors_offre'):
        o['duree_jours'], o['duree_src'] = jours, 'page'
        n += 1
F.write_text(json.dumps(d, ensure_ascii=False, indent=1) + ('\n' if brut.endswith('\n') else ''), encoding='utf-8')
print('durées posées :', n)
