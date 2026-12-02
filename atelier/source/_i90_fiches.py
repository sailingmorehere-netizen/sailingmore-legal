"""Tâche 90 : affiche le corps de quelques fiches de pavillon figées."""
import re
from pathlib import Path

SITE = Path("/opt/data/cache/claude-nuit/travail/projets/sailingmore/site")
for nom in ["0", "b", "noir", "reponse", "substitut-1", "z", "rouge"]:
    s = (SITE / f"pavillon-{nom}.html").read_text(encoding="utf-8")
    i = s.find('<div class="page">')
    j = s.find("<!--cr-debut-->")
    print(nom, re.sub(r"\s+", " ", s[i:j])[:1800])
    t = re.search(r"<title>(.*?)</title>", s).group(1)
    d = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
    print("   TITLE", t, "| DESC", d)
