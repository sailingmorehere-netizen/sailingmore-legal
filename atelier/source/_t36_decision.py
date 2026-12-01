T = ("\n- 01/12/2026 — Lieu des stages (tâche 36) : une page de catégorie ou de catalogue (plusieurs cours ou destinations) "
     "reçoit `hors_offre` ; un cours proposé au choix en plusieurs endroits, ou en ligne, reste sans lieu (pas de lieu "
     "« En ligne ») ; si le lieu nommé (base ou port de départ) est dans un autre pays que celui inscrit, `pays`, "
     "`pays_nom` et `region` le suivent. Réversible : retirer les drapeaux au motif « tâche 36 » ; "
     "relevé dans scripts/lieux_stages36.py.\n")
with open('claude/decisions-prises.md', 'a', encoding='utf-8') as f:
    f.write(T)
