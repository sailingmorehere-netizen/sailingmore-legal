#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 52 : durées (et quelques dates) lues le 02/12/2026 sur la page `lien` ou dans le texte
publié de l'offre. Fourchettes, minimums, soirées, heures et séances : laissés vides.
N'écrit que dans un champ vide ; rejouable. Complète applique_durees_pages_1256.py."""
import json, pathlib

F = pathlib.Path(__file__).resolve().parent.parent / 'projets/sailingmore/stages.json'
# rang : (slug, début du titre, jours, phrase lue)
R = {
    89: ('debirt', 'Zeilen in de Herfstvakantie', 6, 'week 43 (van zo. 18-10-2026 t/m vr. 23-10-2026)'),
    126: ('neilson', 'South Ionian flotilla', 7, 'The one week south Ionian flotilla'),
    127: ('neilson', 'Skippered flotilla', 7, 'your home for the next week'),
    346: ('ultra', 'Fast Track Day Skipper', 12, 'Fast Track Day Skipper 12 days'),
    347: ('ultra', 'Coastal Navigator', 6, 'ISPA Coastal Navigator 6 days'),
    348: ('ultra', 'ISPA Coastal Skipper', 6, 'ISPA Coastal Skipper 6 days'),
    353: ('ultra', 'One-Day Regatta', 1, 'Experience a One-Day Regatta'),
    453: ('rcmar', 'Cursos De Verano', 5, 'Duración: Semanal de 5 días'),
    468: ('plasmenai', 'Clinig Rholio Caiac', 1, '1 diwrnod'),
    480: ('plasmenai', 'Menai Dragons', 6, '6 week programme, on SUNDAY, full day'),
    486: ('soleil', 'Corso Specialistico Uso del Gennaker', 2, 'Durante le due giornate di corso gennaker'),
    511: ('plasmenai', 'Datblygu Eich Caiacio', 5, '5 diwrnod'),
    551: ('soleil', 'Corso di Vela Base', 4, 'Il corso è suddiviso in 4 giornate'),
    567: ('grossefreihe', 'Theoriekurs Sportseeschifferschein', 8, '4 Wochenenden jeweils Sa & So'),
    573: ('soleil', 'Corso Patentino Nautico D1', 4, '4 Giorni'),
    576: ('plasmenai', 'Gwella Eich Caiacio', 5, 'Hyd: 5 diwrnod'),
    577: ('plasmenai', 'Darganfod Caiacio', 5, 'Hyd: 5 diwrnod'),
    583: ('sailway', 'Ruta por las Islas del Algarve', 7, 'travesía en velero de 7 días'),
    618: ('lagoo', 'Praktische Segelschein', 1, 'Ein ganzer Tag'),
    639: ('ventdularge', 'Des Açores', 14, 'Mai 2027 | 14 jours Des Açores à la Bretagne'),
    652: ('ventdularge', 'Transat retour', 25, 'Avril 2027 | 25 jours Transat retour'),
    857: ('nys-skola-ja', 'Základný kurz', 2, '12 hodín na vode počas víkendu'),
    869: ('vega-yacht-v', 'Hétvégi', 6, '2×3 nap (hétvége)'),
    883: ('hetenyi-hajo', 'Vitorlás gyakorló', 2, 'hétvége (21 óra)'),
    885: ('vitorlazas-h', 'Kezdő tengeri', 2, 'Időtartam 2 nap képzés'),
    889: ('red-lotus-sa', 'Curs intensiv C+D+S', 6, '6 zile teorie + practică'),
}
# rang : (debut, fin) — dernière période écrite sur la page (règle de la tâche 60)
DATES = {89: ('2026-10-18', '2026-10-23'), 346: ('2026-05-04', '2026-05-15'),
         347: ('2026-11-03', '2026-11-08'), 348: ('2026-11-03', '2026-11-08')}

brut = F.read_text(encoding='utf-8')
d = json.loads(brut)
n = nd = 0
for rang, (slug, titre, jours, _phrase) in R.items():
    o = d['offres'][rang]
    if not o['ecole_slug'].startswith(slug) or not o['titre'].startswith(titre):
        print('IGNORÉE (offre déplacée) :', rang, o['ecole_slug'], o['titre'])
        continue
    if o.get('hors_offre') or o.get('info'):
        continue
    if o.get('duree_jours') in (None, ''):
        o['duree_jours'], o['duree_src'] = jours, 'page'
        n += 1
    if rang in DATES and not o.get('debut') and not o.get('fin'):
        o['debut'], o['fin'] = DATES[rang]
        nd += 1
F.write_text(json.dumps(d, ensure_ascii=False, indent=1) + ('\n' if brut.endswith('\n') else ''), encoding='utf-8')
print('durées posées :', n, '; offres datées :', nd)
