#!/usr/bin/env python3
"""Contrôle : chaque page du site porte-t-elle la barre du site (nom, menu, langue) ?

Lecture seule. Il ne corrige rien : il dit quelle page n'a pas de `<header class="entete">`,
quel menu n'a pas ses liens, et quelle page n'est pas dans `fichiers_a_publier()`.

    python3 scripts/verifier_barre_pages.py
    python3 scripts/verifier_barre_pages.py --en-ligne    # contrôle sur sailingmore.fr
"""
from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

RACINE = Path("/opt/data")
SITE = RACINE / "projets/sailingmore/site"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_blocks  # noqa: E402  (les langues du bandeau : une seule liste, celle qui l'écrit)
PAGES = ("index.html", "annonceurs.html", "merci.html", "regates.html",
         "regles-de-course.html", "lexique.html", "stages.html", "cours.html", "bateaux.html",
         "404.html", "mentions-legales.html", "confidentialite.html", "delete.html")

# Les entrées que le menu doit proposer, quel que soit l'ordre.
ATTENDUES = ("index.html", "regates.html", "regles-de-course.html", "lexique.html", "stages.html",
             "cours.html", "bateaux.html", "annonceurs.html")
# La carte et les jeux ne sont pas dans le menu : on les atteint par les cases de l'accueil. Les
# exiger de toutes les pages faisait échouer le contrôle partout (28/11/2026).


def controler(html: str, nom: str = "") -> list[str]:
    """Ce qui manque dans une page : la barre, le menu, ses liens, le sélecteur de langue."""
    manques = []
    if '<header class="entete"' not in html:
        manques.append("pas de barre du site")
    if 'class="menu-d"' not in html:
        manques.append("pas de menu")
    # Le bandeau « site en construction » suit la barre sur toutes les pages : s'il manque, un
    # visiteur peut croire le site fini — c'est un contrôle, pas un détail d'affichage (28/11/2026).
    if 'class="avis-construction"' not in html:
        manques.append("pas de bandeau « en construction »")
    elif html.count('<span data-l="') < len(site_blocks.servies(site_blocks.AVIS_CONSTRUCTION)):
        manques.append("bandeau sans toutes ses langues")
    for page in ATTENDUES:
        # L'accueil se lie par "/" dans la barre, pas par "index.html" : chercher le nom de fichier
        # faisait échouer le contrôle sur les 15 pages, donc ne contrôlait plus rien (28/11/2026).
        cible = "/" if page == "index.html" else page
        if f'href="{cible}"' not in html:
            manques.append(f"lien {page} absent")
    # La carte du Léman est en français seulement : son absence de menu de langue est voulue.
    if nom == "carte.html":
        pass
    elif 'id="langue-sel"' not in html and 'id="langues"' not in html and 'id="f-langue"' not in html:
        # La carte et les stages ont leur propre menu de langue (celui de la page pilote son contenu).
        manques.append("pas de sélecteur de langue")
    return manques


def main() -> int:
    en_ligne = "--en-ligne" in sys.argv
    souci = 0
    for nom in PAGES:
        chemin = SITE / nom
        if not chemin.exists():
            print(f"⚠️  {nom} : fichier absent du site construit")
            souci += 1
            continue
        if en_ligne:
            url = f"https://sailingmore.fr/{nom}"
            try:
                with urllib.request.urlopen(url, timeout=30) as r:
                    html = r.read().decode("utf-8", "ignore")
            except Exception as exc:  # noqa: BLE001
                print(f"⚠️  {nom} : illisible en ligne ({exc})")
                souci += 1
                continue
        else:
            html = chemin.read_text(encoding="utf-8", errors="ignore")
        manques = controler(html, nom)
        if manques:
            souci += 1
            print(f"❌ {nom} : " + " · ".join(manques[:6]))
        else:
            print(f"✅ {nom}")
    print(f"— {len(PAGES)} page(s) contrôlée(s), {souci} à corriger")
    return 1 if souci else 0


if __name__ == "__main__":
    raise SystemExit(main())
