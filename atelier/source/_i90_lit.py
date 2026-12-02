"""Tâche 90 : lit une page figée sans sa feuille de style."""
import re
import sys
from pathlib import Path

SITE = Path("/opt/data/cache/claude-nuit/travail/projets/sailingmore/site")
nom = sys.argv[1]
debut = int(sys.argv[2]) if len(sys.argv) > 2 else 0
n = int(sys.argv[3]) if len(sys.argv) > 3 else 9000
s = (SITE / nom).read_text(encoding="utf-8")
css = re.findall(r"<style>(.*?)</style>", s, flags=re.S)
s2 = re.sub(r"<style>.*?</style>", "<style>…</style>", s, flags=re.S)
print(len(s), len(s2), "css:", [len(c) for c in css])
print(s2[debut:debut + n])
