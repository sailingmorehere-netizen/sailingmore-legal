# Tâche 80, étape 4 : repose barre + bandeau sur les pages racine de la copie, par le chemin existant
# (accueil_site.poser_entete_partout, idempotent). Aucun second chemin : on l'appelle, on ne le recopie pas.
import os, sys
os.environ["SITE_ROOT"] = "/opt/data/cache/claude-nuit/travail"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accueil_site
print("SITE =", accueil_site.SITE)
print("pages où la barre a été ajoutée :", accueil_site.poser_entete_partout())
