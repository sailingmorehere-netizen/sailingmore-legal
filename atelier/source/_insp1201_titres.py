import json, re
d = json.load(open('projets/sailingmore/stages.json'))
A = [x for x in d['offres'] if not x.get('hors_offre')]
RX = re.compile(r"(\d+\s*-?\s*(?:days?|day|jours?|journées?|tage?n?|tägig\w*|giorni|giorno|días?|dias?|dagen|dagars|dagar|dages?|dni|nights?|nuits?|nächte|week-?ends?|weeks?|semaines?|settimane?|semanas?|wochen?|weken|h\b|hours?|heures?|stunden|ore\b|horas|uur))|week-?end|wochenend\w*|weekend\w*|\bone[- ]day|half[- ]day|journée|tagestörn|dagcursus|giornata", re.I)
for i, x in enumerate(d['offres']):
    if x.get('hors_offre') or x.get('duree_jours'):
        continue
    if RX.search(x['titre']) or x.get('duree_texte'):
        print(i, x['ecole'], '|', x['titre'], '|', x.get('duree_texte') or '', '|', x.get('debut'))
print('--- debut sans fin')
for i, x in enumerate(d['offres']):
    if not x.get('hors_offre') and x.get('debut') and not x.get('fin'):
        print(i, x['ecole'], '|', x['titre'], x['debut'], x.get('duree_jours'))
