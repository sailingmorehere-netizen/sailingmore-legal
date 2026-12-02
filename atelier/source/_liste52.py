import json, collections
L = json.load(open('projets/sailingmore/stages.json'))['offres']
v = [(i, e) for i, e in enumerate(L) if e.get('duree_jours') in (None, '') and not e.get('info')]
print(len(v), 'hors info ; hors_offre', sum(bool(e.get('hors_offre')) for _, e in v))
for i, e in v:
    if e.get('hors_offre'):
        continue
    print(i, e['ecole_slug'][:12], '|', e['titre'][:70], '|', (e.get('duree_texte') or '')[:30], '|', e['lien'].split('//')[-1][:90])
