"""Tâche 90 : cours_page.ecrire_page vers un dossier d'essai (sans la découpe, que le sitemap de la copie bloque)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cours_page  # noqa: E402

sortie = Path("/opt/data/cache/claude-nuit/travail/_i90_sortie")
cours_page.ecrire_page(sortie)
fiches = sorted(p.name for p in sortie.glob("pavillon-*.html"))
svg = sorted(p.name for p in (sortie / "pavillons").glob("*.svg"))
c = (sortie / "cours.html").read_text(encoding="utf-8")
print("cours.html", len(c), "octets ·", c.count('class="chap"'), "chapitres ·", c.count("pav-grille-tout"), "grilles ·",
      c.count("pav-signaux"), "signaux ·", c.count("vhf-canaux"), "vhf")
print(len(fiches), "fiches ·", len(svg), "svg")
