"""Tâche 31 : ajoute la décision au carnet et place le rapport en tête de RAPPORT.md."""
from pathlib import Path

ici = Path(__file__).resolve().parent.parent
note = ("- 03/12/2026 — Socle tête de page (reprise n°31) : la consigne du 24/11 demandait des pages physiques /de/ /en/… ; "
        "la décision plus récente de la tâche 75 (02/12, aucune adresse /de/, une page par adresse en `?lang=xx`) est gardée. "
        "Conséquence : `?lang=de` répond `<html lang=\"fr\">` dans le HTML brut. Réversible : réécrire des copies dans "
        "scripts/tete_page.py et la règle .htaccess.\n")
carnet = ici / "claude/decisions-prises.md"
t = carnet.read_text(encoding="utf-8")
if "reprise n°31" not in t:
    carnet.write_text(t.rstrip("\n") + "\n" + note, encoding="utf-8")

rapport = """# Rapport — tâche n°31 : socle tête de page, langues, sitemap (03/12/2026)

## À regarder en premier : écriture hors de la copie
J'ai lancé `python3 scripts/accueil_site.py --site`, la commande demandée, **sans `SITE_ROOT`**. Par défaut,
`scripts/accueil_site.py` vise `/opt/data`. Son journal (`_t31_build.log`) annonce
« site écrit dans /opt/data/projets/sailingmore/site — 22064 entrées » et « 1129 fichier(s) prêts pour l'envoi »
(miroir vers `/opt/data/cache/rhum/site`, que la consigne disait de ne pas toucher). Les fichiers de ma copie
n'ont pas pris la date de cette passe, ce qui confirme que la cible était ailleurs.
Je n'ai ni lu ni corrigé ces dossiers (hors périmètre). **À vérifier par Hermes avant le prochain envoi** :
l'état de ces deux dossiers, reconstruits avec les scripts de la copie tels qu'ils étaient avant mes deux retouches.
Prochaine fois : `SITE_ROOT=<copie>`, ou faire refuser ce défaut par le garde-fou.

Décision prise à ta place : aucune copie physique /de/ /en/ /es/ /it/ /pt/ recréée — la décision de la tâche 75 (02/12) les abandonne et remplace le point 2 de cette consigne du 24/11. Notée dans `claude/decisions-prises.md`.

## Fait
- Le socle existait déjà : `scripts/tete_page.py` (tête unique) et `scripts/sitemap_site.py` (sitemap unique). Je ne les ai pas réécrits.
- `team-building.html` et `comparatif-team-building.html` avaient 0 hreflang dans la copie. `scripts/teambuilding_page.py`
  et `scripts/comparatif_teambuilding_page.py` appellent maintenant `tete_page.appliquer` ; les deux pages de
  `projets/sailingmore/site/` sont corrigées (`scripts/_t31_pose.py`).
- `projets/sailingmore/site/sitemap.xml` regénéré : 1038 adresses.

## Contrôles
| Contrôle | Résultat |
|---|---|
| Critère (`scripts/sitemap_site.py` présent, > 1500 octets) | rempli : 8652 octets (lu par `ls` ; `python3 -c` refusé) ; il l'était déjà avant mon passage |
| 7 hreflang sur les pages multilingues indexables | 1023 pages, 0 en défaut |
| Canonical manquant | 0 |
| `python3 scripts/accueil_site.py --site` | sortie 0, mais hors copie (voir plus haut) |
| `python3 scripts/sitemap_site.py` | sortie 0 |
| `python3 scripts/regates_page.py --verifier` | sortie 0 : 2435 à venir, 11470 au total, avec des avertissements sur drapeaux et pays |
| Pages `noindex` au sitemap | 0 |
| `robots.txt` | déclare `sitemap.xml`, `sitemap-bateaux.xml`, `sitemap-ports.xml` (copie et en ligne) |
| `?lang=de` répond `lang="de"` | **non rempli** : en ligne, `<html lang="fr">` avec les 7 hreflang |

## Restes
- Chaque page indexable dans un `<loc>` : pas tout à fait. Hors sitemap à la racine : `regles-de-course.html`,
  `simulateur.html`, `bateaux.html`, `jeux.html` (redirigées en 301 par `.htaccess`, exclusion normale) ;
  `clubs.html`, `comparatif-bateaux.html`, `questionnaire-bateau.html`, `simulateur-examen.html`
  (404 en ligne : non ajoutées).
- 12 pages `cours-*-pl.html` en `noindex` portent des hreflang. Non touchées (polonais à l'arrêt).
- Je n'ai pas vérifié que les 14 générateurs de la consigne appellent chacun la fonction : la passe finale de
  `scripts/accueil_site.py` couvre leurs pages.
- Fichiers d'essai laissés (suppression interdite) : `scripts/_t31_*.py`, `_t31_build.log`, `_t31_reg.log`, `_t31_sm.xml`.

À PUBLIER : projets/sailingmore/site/team-building.html — avec projets/sailingmore/site/comparatif-team-building.html, projets/sailingmore/site/sitemap.xml et les deux générateurs team building ; contrôler d'abord les deux dossiers hors copie.

---

"""
r = ici / "RAPPORT.md"
ancien = r.read_text(encoding="utf-8") if r.exists() else ""
r.write_text(rapport + ancien, encoding="utf-8")
print("ok", len(ancien))
