"""Tâche 85 : les générateurs sortent-ils du D5 ? Fiches d'essai, sommaire, escale et carte, sans toucher au site."""
import py_compile
import subprocess
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
for n in ("ports_fiches", "ports_escale", "_generer_ports", "ports_html_statique", "ports_i18n", "ports_i18n_textes",
          "peau_d5_ports", "accueil_site"):
    py_compile.compile(str(ICI / f"{n}.py"), doraise=True)
print("compilation OK")
r = subprocess.run([sys.executable, str(ICI / "ports_fiches.py"), "--essai", "20"], capture_output=True, text=True, cwd=ICI.parent)
print(r.returncode, r.stdout.strip(), r.stderr[-1500:])

import peau_d5_ports as D5
import ports_fiches as pf
import ports_escale
import ports_html_statique
import ports_i18n

vieux = ("e23a3e", "0f2a3c", "0f2438", "0b1d2a")


def bon(t):
    return 'data-peau="d5"' in t and not any(c in t.lower() for c in vieux) and "École de voile en ligne" not in t


essai = sorted((ICI.parent / "cache/scratch/ports-essai").glob("*.html"))
poses = []
for f in essai:
    p = ports_i18n.poser(f.read_text(encoding="utf-8"), f"ports/{f.name}")
    poses.append(bon(p) and p.count('<header class="entete">') == 1 and p.count('class="avis-construction"') == 1
                 and not any(ports_i18n.controle(p, f"ports/{f.name}", lg) for lg in ports_i18n.LG))
print(f"fiches d'essai : {len(essai)} ; D5 + couche de langue sans trou : {sum(poses)}")

conn = sqlite3.connect(f"file:{pf.DB}?mode=ro", uri=True)
lieux = pf.lire(conn)
conn.close()
par = {}
for p in lieux:
    par.setdefault(p["pays"], []).append(p)
for rel, page in (("ports/index.html", pf.page_index(lieux, par)), ("ports/escale.html", ports_escale.PAGE)):
    d = ports_i18n.poser(D5.habiller(page, rel), rel)
    print(rel, "D5", bon(d), "trous", {lg: ports_i18n.controle(d, rel, lg)[:3] for lg in ports_i18n.LG if ports_i18n.controle(d, rel, lg)})
t = (D5.tete_page.SITE / "ports.html").read_text(encoding="utf-8")
s = ports_html_statique.poser("<html lang=\"fr\"><head></head><body>" + t[t.find("<script>\nvar TERRES"):] if "<script>\nvar TERRES" in t else t)
print("bloc statique sans couleur écrite :", 'id="ports-statique">' in s and "#eef3f7\">" not in s)
c = (D5.tete_page.SITE / "ports.html").read_text(encoding="utf-8")
for m in ("<style", 'id="ports-statique">', '<header class="entete">', 'class="retour"', "<footer", 'id="carte"'):
    print("ports.html", m, c.count(m))
print("passer() sur le site basculé :", D5.passer())
e = (D5.tete_page.SITE / "ports/escale.html").read_text(encoding="utf-8")
print(e[:200])
print(e[e.find('<header class="entete">') - 100:e.find('<header class="entete">') + 80])
a = (D5.tete_page.SITE / "ports/aci-marina-dubrovnik-croatie-5042.html").read_text(encoding="utf-8")
print(len(a), a[a.find("<body>"):a.find("<body>") + 200], "\n...", a[a.find("</main>") - 200:a.find("</main>") + 700])
