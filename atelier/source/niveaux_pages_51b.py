"""Tâche 51 (reprise du 02/12/2026) : niveaux écrits d'après une phrase de la page `lien`, et pages non-offres
marquées `hors_offre` + `info` (rien supprimé). Repérage par (lien, titre), rejouable sans effet."""
import json, sys
from pathlib import Path

sys.path.insert(0, 'scripts')
import stages_page as SP

F = Path('projets/sailingmore/stages.json')
# index relevé le 02/12/2026 : (niveau, début du titre, phrase de la page)
NIVEAUX = {
    47: ('confirme', 'Manoeuvre Under Power', 'Aimed at sailors with skippering experience'),
    70: ('intermediaire', 'RYA ICC Assessment', 'Knowledge and practical ability equivalent to Day Skipper standard'),
    146: ('tous_niveaux', 'APNEA A VELA', 'adatto a tutti i livelli'),
    290: ('tous_niveaux', 'CWO jachtzeilen', 'niveaux I à III, dès « geen of (zeer) weinig zeilervaring »'),
    292: ('tous_niveaux', 'Zeilles op eigen schip', 'sluit geheel aan bij uw persoonlijk niveau'),
    456: ('tous_niveaux', 'Sailing Mile', 'aimed at all levels of student'),
    656: ('debutant', 'Superyacht Steward', 'With no prior experience required'),
    870: ('tous_niveaux', 'Egyéni kurzus', 'kezdőtől haladóig, quel que soit le niveau'),
    890: ('debutant', 'Curs C+S', 'Nu este necesara experienta anterioara pentru a incepe un curs de navigatie'),
    967: ('intermediaire', 'Szkoła Regatowa, poziom 1', 'musisz posiadać minimum stopień żeglarza jachtowego'),
    971: ('intermediaire', 'Kappseglingskurs', 'Dig som tagit silvermärke'),
}
NON_OFFRES = {
    79: ('Open Day', 'journée portes ouvertes gratuite'),
    159: ('La vela no termina', 'article d’actualité'),
    160: ('Todo listo', 'article d’actualité'),
    174: ('Angebote für Studenten', 'page de remises étudiants'),
    203: ('Paseo en Barco', 'promenade touristique en vedette'),
    241: ('RYA Motorboat Training Courses', 'page catalogue'),
    255: ('RYA Commercial Endorsement', 'page catalogue'),
    449: ('Starlight', 'excursion d’observation des étoiles'),
    525: ('Escapada Rom', 'séjour romantique à bord'),
}

brut = F.read_text(encoding='utf-8')
d = json.loads(brut)
L = d['offres']
for i, (nv, titre, phrase) in NIVEAUX.items():
    o = L[i]
    assert o['titre'].startswith(titre), (i, o['titre'])
    if not o.get('niveau'):
        o['niveau'], o['niveau_src'] = nv, 'page'
for i, (titre, motif) in NON_OFFRES.items():
    o = L[i]
    assert o['titre'].startswith(titre), (i, o['titre'])
    o['hors_offre'], o['info'], o['hors_offre_motif'] = True, True, 'tâche 51 : ' + motif
F.write_text(json.dumps(d, ensure_ascii=False, indent=2) + ('\n' if brut.endswith('\n') else ''), encoding='utf-8')

print('niveaux', len(NIVEAUX), 'non-offres', len(NON_OFFRES))
print('non-offres encore affichables :', sum(SP.affichable(L[i]) for i in NON_OFFRES))
print('hors_offre affichables (toute la base) :', sum(SP.affichable(o) for o in L if o.get('hors_offre')))
vides = [o for o in L if not o.get('niveau')]
print('sans niveau', len(vides), '| dont hors_offre ou info', sum(bool(o.get('hors_offre') or o.get('info')) for o in vides))
