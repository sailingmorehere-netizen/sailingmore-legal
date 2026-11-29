import json, re
d = json.load(open('projets/sailingmore/stages.json'))['offres']
m = [e for e in d if e.get('duree_jours') in (None, '', []) and not e.get('hors_offre')]
R = re.compile(r'rya|asa|ispa|cwo|powerboat|competent|skipper|kurs|cours|stage|course|corso|week|tag|day|jour|giorn|dni|nap|curs|cursus|les\b|camp', re.I)
for e in m:
    if R.search(e['titre']) and e['ecole'] not in ('UKSA',):
        print(e['ecole'][:12], '|', e['titre'][:75], '|', e.get('duree_texte'))
