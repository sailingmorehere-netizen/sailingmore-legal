from pathlib import Path

f = Path(__file__).resolve().parents[1] / "claude/decisions-prises.md"
t = f.read_text(encoding="utf-8")
if "famille divers (tâche 84" not in t:
    ligne = ("- 03/12/2026 — Design D5, famille divers (tâche 84 de la liste de reprise) : parti « la fiche » pour les 21 pages ; "
             "passe d'habillage scripts/peau_d5_divers.py après les générateurs (texte et <head> de référencement inchangés) ; "
             "les stories reçoivent la barre et le pied du socle ; carte.html et jeux.html restent des redirections ; "
             "les pages légales déjà en D5 ne repassent plus par l'ancien habillage. Réversible : retirer l'appel "
             "`peau_d5_divers` d'accueil_site et de site_story_du_jour, rétablir la feuille de la story, reprendre les pages d'avant.\n")
    f.write_text(t.rstrip("\n") + "\n" + ligne, encoding="utf-8")
    print("décision notée")
