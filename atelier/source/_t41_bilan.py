"""Tâche 41 : bilan des offres sans lieu et état des titres génériques."""
import json

L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
M = [o for o in L if not o.get('lieu')]
print('sans lieu', len(M), '| hors_offre', sum(bool(o.get('hors_offre')) for o in M),
      '| affichées', sum(not o.get('hors_offre') for o in M))
for i, o in enumerate(L):
    if o['titre'] in ('Infos pratiques', 'Ecole de croisière'):
        print(i, o['titre'], '| lieu', o.get('lieu'), '| hors', o.get('hors_offre'), '|', o.get('hors_offre_motif'), '|', o['lien'])
