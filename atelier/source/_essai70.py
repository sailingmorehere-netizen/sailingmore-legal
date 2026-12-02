"""Tâche 70 : contrôle la syntaxe du JavaScript de la page des régates, si node est là. Lecture seule."""
import re
import shutil
import subprocess
from pathlib import Path

h = (Path(__file__).resolve().parent.parent / "projets/sailingmore/site/regates.html").read_text(encoding="utf-8")
js = max(re.findall(r"<script>(.*?)</script>", h, re.S), key=len)
node = shutil.which("node")
if not node:
    print("node absent : syntaxe non vérifiée")
else:
    r = subprocess.run([node, "--check", "-"], input=js, capture_output=True, text=True, timeout=60)
    print("syntaxe JS OK" if r.returncode == 0 else r.stderr[-800:])
