ligne = ("- 02/12/2026 — Stages, niveau (tâche 51, reprise) : 101 pages d’offres sans drapeau relues ; 11 niveaux posés "
         "d’après la page, 9 non-offres marquées hors_offre + info (scripts/niveaux_pages_51b.py). 233 → 222 manquants, "
         "seuil 90 non atteint : 141 des 222 sont hors_offre ou info, aucun niveau inventé. Hors info : 84/780. "
         "Ne pas remettre en file sans ajouter --hors-info au critère. Réversible : retirer niveau et niveau_src sur les "
         "indices du script, et les drapeaux au motif « tâche 51 : … ».\n")
p = 'claude/decisions-prises.md'
t = open(p, encoding='utf-8').read()
if 'tâche 51, reprise' not in t:
    open(p, 'a', encoding='utf-8').write(('' if t.endswith('\n') else '\n') + ligne)
print('ok')
