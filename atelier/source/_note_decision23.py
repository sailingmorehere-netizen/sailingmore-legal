"""Tâche 23 : ajoute une ligne au carnet des décisions (une seule fois)."""
from pathlib import Path

f = Path(__file__).resolve().parent.parent / "claude/decisions-prises.md"
ligne = ("- 02/12/2026 — Stages, lieu (tâche 23 de la reprise) : les 26 pages `lien` sans lieu relues (GET simple) : "
         "20 répondent 403 (18 Sailing Virgins, 2 Vent du Large), non contournées ; les 6 lisibles ne nomment aucun lieu "
         "pour l'offre. stages.json non modifié, 26 manquants, seuil 15 NON atteint. Même constat qu'aux tâches 41 et 24 : "
         "ne plus remettre en file tant que le critère compte les `hors_offre` (16 des 26 ; sans eux 10 ≤ 15). "
         "Réversible : rien à défaire.\n")
t = f.read_text(encoding="utf-8")
if "tâche 23 de la reprise" not in t:
    f.write_text(t.rstrip("\n") + "\n" + ligne, encoding="utf-8")
    print("ajoutée")
