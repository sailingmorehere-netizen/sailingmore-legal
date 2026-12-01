#!/usr/bin/env python3
"""Lit une page (curl) et la garde en texte dans tmp_tb/pages/ : 1re ligne = URL.
    python3 scripts/_lit_page_tb.py <url> <nom>
"""
import html
import re
import subprocess
import sys
from pathlib import Path

url, nom = sys.argv[1], sys.argv[2]
brut = subprocess.run(["curl", "-s", "-L", "-m", "30", url], capture_output=True).stdout.decode("utf-8", "replace")
t = re.sub(r"(?s)<(script|style).*?</\1>", "", brut)
t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
t = re.sub(r"\n\s*\n+", "\n", t).strip()
dest = Path(__file__).resolve().parent.parent / "tmp_tb/pages" / f"{nom}.txt"
dest.write_text(url + "\n" + t + "\n", encoding="utf-8")
print(len(brut), "octets lus ;", len(t), "caractères de texte")
print(t[:4000])
