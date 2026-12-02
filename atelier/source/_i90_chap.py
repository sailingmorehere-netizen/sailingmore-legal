"""Tâche 90 : montre le corps d'une page de chapitre figée (après le dernier script d'en-tête)."""
import re
import sys
from pathlib import Path

SITE = Path("/opt/data/cache/claude-nuit/travail/projets/sailingmore/site")
nom = sys.argv[1]
debut = int(sys.argv[2]) if len(sys.argv) > 2 else 0
n = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
s = (SITE / nom).read_text(encoding="utf-8")
i = s.find('<div class="page">')
j = s.find("<!--cr-debut-->")
corps = s[i:j]
corps = re.sub(r"\n{3,}", "\n", corps)
print(len(corps))
print(corps[debut:debut + n])
