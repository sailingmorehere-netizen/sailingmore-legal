"""Tâche 90 : format des lignes `cours.html` du sitemap de la copie."""
import re
from pathlib import Path

sm = Path("/opt/data/cache/claude-nuit/travail/projets/sailingmore/site/sitemap.xml").read_text(encoding="utf-8")
for m in re.finditer(r"<url><loc>https://sailingmore\.fr/cours\.html</loc>.*", sm):
    print(repr(m.group(0)[:400]))
print(sm.count("<url>"), "url ;", len(re.findall(r"<loc>https://sailingmore\.fr/cours-", sm)), "lignes cours-*")
