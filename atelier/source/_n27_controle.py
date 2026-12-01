#!/usr/bin/env python3
"""Tâche 27 : liens des sommaires de cours (en ligne et dans la copie), pages cibles présentes ou non."""
import pathlib
import re
import urllib.error
import urllib.request

S = pathlib.Path(__file__).resolve().parent.parent / "projets/sailingmore/site"


def lire(u, methode="GET"):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, method=methode), timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""


for suf in ("", "-en", "-de", "-it", "-es", "-pt"):
    nom = f"cours{suf}.html"
    for lieu in ("ligne", "copie"):
        html = lire("https://sailingmore.fr/" + nom)[1] if lieu == "ligne" else (S / nom).read_text(encoding="utf-8")
        liens = sorted(set(re.findall(r'href="(cours-[^"#?:]+\.html)', html)))
        if lieu == "ligne":
            morts = [x for x in liens if lire("https://sailingmore.fr/" + x, "HEAD")[0] != 200]
        else:
            morts = [x for x in liens if not (S / x).exists()]
        glisses = [x for x in liens if re.match("cours-(kite|wingfoil|paddle|planche|pumpfoil)", x)]
        meteo = [x for x in liens if "meteo" in x]
        print(nom, lieu, "| liens", len(liens), "| glisses", len(glisses), "| meteo", meteo, "| morts", len(morts), morts)

# Les pages visées par la tâche, dans la copie : taille, noindex, exercices, ancres
for base in ("cours-kite", "cours-wingfoil", "cours-paddle", "cours-planche", "cours-pumpfoil",
             "cours-la-meteo-du-lac", "cours-la-meteo-cotiere", "cours-la-meteo-au-large", "cours-la-meteo-de-regate"):
    ligne = []
    for suf in ("", "-en", "-de", "-it", "-es", "-pt"):
        f = S / f"{base}{suf}.html"
        if not f.exists():
            ligne.append(f"{suf or '-fr'}:ABSENTE")
            continue
        h = f.read_text(encoding="utf-8")
        ligne.append(f"{suf or '-fr'}:{len(h) // 1024}k exo={h.count('class=\"exo')} noindex={'noindex' in h}")
    print(base, " ".join(ligne))
