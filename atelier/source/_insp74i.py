"""Usage unique (tâche 74) : 4 durées lues le 03/12, ajoutées à la liste ; 3 pages qui ne sont pas des offres."""
import json, os
os.chdir('/opt/data/cache/claude-nuit/travail')
F = 'projets/sailingmore/stages.json'
brut = open(F, encoding='utf-8').read()
d = json.loads(brut)
act = [o for o in d['offres'] if not o.get('hors_offre')]
L = 'scripts/stages_restaure_74.json'
S = json.load(open(L, encoding='utf-8'))
for ecole, titre, j, src in (('NYS', 'Ochutnávka jachtingu (2 hodiny)', 1, 'titre : sortie de 2 heures'),
                             ('Good Captain', 'Discover Sailing (2 ore)', 1, 'titre : sortie de 2 heures'),
                             ('Segelschule Schluchsee', 'Schnuppern', 1, 'page : Dauer 10–17 Uhr'),
                             ('', 'Stage de voile hauturier antilles', 7, 'page : d’une durée d’une semaine')):
    c = [o for o in act if o['titre'] == titre and o['ecole'].startswith(ecole)]
    if len(c) != 1:
        print('non retrouvée', titre, len(c))
        continue
    if not any(s['lien'] == c[0]['lien'] and s['titre'] == titre and s['champ'] == 'duree_jours' for s in S):
        S.append({'lien': c[0]['lien'], 'titre': titre, 'champ': 'duree_jours', 'valeur': j, 'src': src, 'origine': 'tâche 74'})
json.dump(S, open(L, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
n = 0
for o in act:
    motif = None
    if o['titre'].startswith('Which Sailing Course Is Right for You'):
        motif = 'page guide, pas une offre (lue le 03/12, tâche 74) ; le montant affiché n’y figure pas'
    elif o['lien'].rstrip('/').endswith(('/jeugdzeilkamp/boten', '/jeugdzeilkamp/de-ark')):
        motif = 'page d’information (bateaux / hébergement) d’après son titre et son adresse, pas une offre (tâche 74, page en 403)'
    if motif:
        o['hors_offre'], o['hors_offre_motif'] = True, motif
        n += 1
        print('hors offre :', o['ecole'], '|', o['titre'], '|', o.get('prix_eur'))
lignes = brut.split('\n')
ind = len(lignes[1]) - len(lignes[1].lstrip()) if len(lignes) > 2 else None
open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=ind, separators=None if ind is not None else (',', ':')) + ('\n' if brut.endswith('\n') else ''))
print('retirées', n, 'liste', len(S))
