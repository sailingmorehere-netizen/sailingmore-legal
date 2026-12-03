"""Tâche 31 : pose la tête de page sur les deux pages team building de la copie (head seul, idempotent)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402

for nom in ("team-building.html", "comparatif-team-building.html"):
    f = tete_page.SITE / nom
    f.write_text(tete_page.appliquer(f.read_text(encoding="utf-8"), nom), encoding="utf-8")
    print(nom, "posée")
