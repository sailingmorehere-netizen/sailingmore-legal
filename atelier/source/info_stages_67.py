#!/usr/bin/env python3
"""Tâche 67 : marque info:true les entrées sans debut/fin/duree_jours/prix_eur (pages d'information),
puis écrit 'niveau' d'après le TITRE seul (toutes écoles, mots multilingues) pour les offres réelles.
Rien n'est supprimé ; rien n'est écrit quand le titre ne le dit pas."""
import json, re
CH = 'projets/sailingmore/stages.json'
v = lambda x: x in (None, '', [])
CONF = re.compile(r'yachtmaster|coastal skipper|ocean|offshore|advanced|fortgeschritten|expert|racing|regatt|regata|regate|race|competi[cç]|wedstrijd|performance|ilca|j/70|j80|tactic|tattica|r[eé]gate|stage r', re.I)
INTER = re.compile(r'day skipper|dayskipper|intermediate|improver|refresher|auffrischung|aufbau|fortbildung|seamanship|navigation|skipper|perfezionamento|perfeccionamiento|ampliaci', re.I)
DEBUT = re.compile(r'competent crew|beginner|start yachting|introduc|taster|discover|first time|level 1|level 2|anf(ä|a)nger|einsteiger|schnupper|grundkurs|sbf|sportboot|try sailing|iniciaci|initiation|d[eé]butant|leren zeilen|zeilkamp|kinder|jugend|youth|junior|j[uú]nior|jeugd|feva|opti|base|bodensee|per\b|licencia|patente|patent|motorbootkurs|principiante|iniziazione|primeiro|iniciante', re.I)
TOUS = re.compile(r'vhf|src\b|radio|funk|marifon|first aid|stcw|survival|private|priv[eé]|tuition|personal|flot|flotilla|excurs|noleggio|charter|skippered|vacanz|holiday|weekend', re.I)
d = json.load(open(CH, encoding='utf-8'))
L = d if isinstance(d, list) else d['offres']
ni = nn = 0
for e in L:
    info = all(v(e.get(c)) for c in ('debut', 'fin', 'duree_jours', 'prix_eur'))
    if info:
        if not e.get('info'):
            e['info'] = True; ni += 1
        continue
    if v(e.get('niveau')):
        t = e.get('titre') or ''
        for niv, rx in (('confirme', CONF), ('intermediaire', INTER), ('debutant', DEBUT), ('tous_niveaux', TOUS)):
            if rx.search(t):
                e['niveau'] = niv; nn += 1; break
json.dump(d, open(CH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('info posé :', ni, '| niveaux écrits :', nn)
