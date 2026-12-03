"""Tâche 85 : réécrit le seul dictionnaire partagé (textes de la barre et du pied D5), sans toucher aux pages."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ports_i18n as I

f = I.SITE / "js" / "ports-langues.js"
avant = f.read_text(encoding="utf-8")
f.write_text(I.script_partage(), encoding="utf-8")
print(len(avant), "->", len(f.read_text(encoding="utf-8")), "« About us » présent :", "About us" in f.read_text(encoding="utf-8"))
for a in (["scripts/verifie_peau_d5.py", "ports"], ["scripts/verifie_socle_d5.py"]):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True)
    print(r.returncode, r.stdout.strip())
