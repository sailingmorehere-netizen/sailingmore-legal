L = ("\n- 02/12/2026 — Stages, debut/fin (tâche 21) : 380 liens relus ; 2 offres Weber datées (Jugendsegelkurs : première session "
     "05–16/07/2027 telle qu'écrite ; SSS : début 02/11/2027 seul). Championnat Laboratorio Nautico déjà commencé : non daté. "
     "582 → 580, seuil 450 non atteint, aucune date déduite ; 403 non contournés. Ne plus remettre en file avec ce critère : "
     "exclure les 145 `hors_offre` (435 restants, sous 450) ou fixer un autre seuil. Réversible : stages.json.bak-avant-21.\n")
with open('claude/decisions-prises.md', 'a', encoding='utf-8') as f:
    f.write(L)
R = """# Tâche n°21 — dates debut/fin des stages : critère NON atteint

Décision prise à ta place : début de championnat déjà passé (Laboratorio Nautico) laissé sans date ; première session Weber jeunes écrite telle quelle — règles déjà posées (tâches 22, 50, 61).

**Résultat** : `python3 scripts/verifie_trou_base.py stages debut 450` → manque 580/986, sortie en échec (582 avant).

**Fait**
- `scripts/_balaie21.py` : 380 liens distincts des offres sans début (hors `hors_offre`) ; 333 lus, 37 en 403 (non contournés), 10 autres erreurs.
- Recherche de dates 2027 écrites en chiffres ou avec le mois : 14 liens (16 offres) en montrent une. J'ai lu en détail Weber, Laboratorio Nautico et Gillelejé ; les autres jugés sur extrait (périodes exclues, échéance de décret, actualités en marge, année de saison). Ce balayage ne voit pas les dates sans année accolée.
- `scripts/releve_dates_stages21.py --ecrit` : 2 offres écrites dans `projets/sailingmore/stages.json` (sauvegarde `projets/sailingmore/stages.json.bak-avant-21`).
  - Weber Jugendsegelkurs : 05/07/2027 → 16/07/2027, 12 jours. À vérifier : la même page dit « 1 Woche ».
  - Weber SSS : début 02/11/2027, pas de fin écrite.
- Décision ajoutée à `claude/decisions-prises.md`.

**Pourquoi 450 n'est pas atteint** : il manque encore 130 dates, et les passes 9, 38 et celle-ci en trouvent de moins en moins (12, 1, 2). Je ne les obtiendrais qu'en inventant.

**Pour Hermes** : ne pas remettre en file à l'identique. 145 des 580 sont `hors_offre` ; sans elles il en reste 435, sous le seuil. Changer le critère (compter hors `hors_offre`) ne m'appartient pas, je ne l'ai pas touché. Sinon, attendre la parution des calendriers 2027.

Pages non reconstruites ici.

À PUBLIER : projets/sailingmore/stages.json — reconstruction des pages de stages et mise en ligne par la porte.
"""
open('RAPPORT.md', 'w', encoding='utf-8').write(R)
