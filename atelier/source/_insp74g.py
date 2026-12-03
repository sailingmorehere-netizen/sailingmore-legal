"""Usage unique (inspection, tâche 74) : fabrique scripts/stages_restaure_74.json, la liste des relevés
déjà faits (30/11 → 03/12) que la base courante a perdus. Clé : (lien, titre)."""
import ast, json, os
os.chdir('/opt/data/cache/claude-nuit/travail')
cur = json.load(open('projets/sailingmore/stages.json'))['offres']
idx = {}
for o in cur:
    idx.setdefault((o.get('lien'), o.get('titre')), o)
S = {}


def vide(v):
    return v in (None, '')


def pose(o, champ, v, src, origine):
    if o is None or o.get('hors_offre') and champ != 'lieu' or not vide(o.get(champ)):
        return
    S.setdefault((o['lien'], o['titre'], champ), {'lien': o['lien'], 'titre': o['titre'], 'champ': champ,
                                                   'valeur': v, 'src': src, 'origine': origine})


# 1. copie de la base du 03/12 11 h 11 : dates, durées, lieux
for x in json.load(open('cache/stages.avant-t58.json'))['offres']:
    o = idx.get((x.get('lien'), x.get('titre')))
    if o is None:
        continue
    if not vide(x.get('debut')) and x['debut'] >= '2026-12-03' and vide(o.get('debut')):
        for c in ('debut', 'fin', 'duree_jours'):
            if not vide(x.get(c)):
                pose(o, c, x[c], 'relevé du 02-03/12', 'cache/stages.avant-t58.json')
    if not vide(x.get('lieu')) and x['lieu'] != 'En ligne':  # décision tâche 36 : pas de lieu « En ligne »
        pose(o, 'lieu', x['lieu'], x.get('lieu_src') or 'page', 'cache/stages.avant-t58.json')
# 2. durées relevées par les tâches 1256, 52 (rang vérifié par école et titre) ; les dates passées ne reviennent pas
for f in ('scripts/applique_durees_pages_1256.py', 'scripts/applique_durees_pages_52.py'):
    env = {}
    for n in ast.parse(open(f).read()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'R':
            env = ast.literal_eval(n.value)
    if '1256' in f:
        for r, t in ((851, 'Osnovni tečaj jadranja – oktober'), (852, 'Osnovni tečaj jadranja – maj'),
                     (853, 'Nadaljevalni tečaj jadranja – oktober'), (854, 'Nadaljevalni tečaj jadranja – maj')):
            env[(r, 'north-adriatic-sailing-academy-na-sa', t)] = (3, 'Trajanje tečaja petek, sobota in nedelja')
        lignes = [(k[0], k[1], k[2], v[0], v[1]) for k, v in env.items()]
    else:
        lignes = [(k, v[0], v[1], v[2], v[3]) for k, v in env.items()]
    for rang, slug, titre, j, phrase in lignes:
        o = cur[rang]
        if not (o.get('ecole_slug', '').startswith(slug) and o['titre'].startswith(titre)):
            c = [z for z in cur if z.get('ecole_slug', '').startswith(slug) and z['titre'].startswith(titre)]
            o = c[0] if len(c) == 1 else None
            if o is None:
                print('non retrouvée', f[-8:], slug, titre, len(c))
        if o is not None:
            pose(o, 'duree_jours', j, 'page : ' + phrase, f)
# 3. tâche 61
for c in json.load(open('scripts/stages_duree_relevee_61.json')):
    pose(idx.get((c['lien'], c['titre'])), c['champ'], c['valeur'], 'page : ' + c['src'], 'scripts/stages_duree_relevee_61.json')
json.dump(list(S.values()), open('scripts/stages_restaure_74.json', 'w'), ensure_ascii=False, indent=1)
import collections
print(len(S), collections.Counter((k[2]) for k in S))
