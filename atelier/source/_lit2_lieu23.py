"""Tâche 23 : texte entier des deux stages Slowlife affichés sans lieu (GET seul)."""
import html
import re
import subprocess

for chemin in ("stage-decouverte", "stage-de-voile-hauturier"):
    c = subprocess.run(["curl", "-sL", "--max-time", "25", "https://ecoledecroisiereslowlife.com/" + chemin],
                       capture_output=True).stdout.decode("utf-8", "replace")
    s = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", c)
    print("==", chemin)
    print(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()[:4000])
