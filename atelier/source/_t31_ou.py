"""Où écrit la reconstruction ? Lecture seule."""
import os
import time
from pathlib import Path

ici = Path(__file__).resolve().parent.parent
print("SITE_ROOT =", os.environ.get("SITE_ROOT"))
for rel in ("projets", "projets/sailingmore", "projets/sailingmore/site", "cache", "cache/rhum/site"):
    p = ici / rel
    print(rel, "lien ->" if p.is_symlink() else "dossier", p.resolve(), p.exists())
for rel in ("projets/sailingmore/site/index.html", "projets/sailingmore/site/sitemap.xml",
            "projets/sailingmore/site/team-building.html", "projets/sailingmore/site/sitemap-ports.xml"):
    p = ici / rel
    if p.exists():
        print(rel, time.strftime("%H:%M:%S", time.gmtime(p.stat().st_mtime)))
print("maintenant", time.strftime("%H:%M:%S", time.gmtime()))
