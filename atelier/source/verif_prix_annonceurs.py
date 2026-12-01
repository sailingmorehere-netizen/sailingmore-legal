"""Contrôle de la tâche 50 : quatre formules à 390 · 490 · 590 · 1 290 €, sans concours.

Bibliothèque standard seulement : `site_blocks.py` est lu par `ast`, jamais importé (il demande PIL).
Sortie 0 si tout tient, 1 sinon avec la liste des écarts.
"""
import ast
import re
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
SITE = R / "projets/sailingmore/site"
PRIX = ["390 €", "490 €", "590 €", "1 290 €"]
NB = [2, 4, 5, 12]
LANGUES = {"fr", "en", "de", "it", "es", "pt"}
CONCOURS = re.compile(r"(?i)concours|concorso|concorsi|sorteo|passatempo|gewinnspiel|giveaway|tirage au sort|un tirage|"
                      r"jeu_concours|estrazione|sorteio|ziehung|prize draw")
ecarts = []


def veut(ok, quoi):
    if not ok:
        ecarts.append(quoi)


def affectation(fichier, nom):
    for n in ast.parse((R / "scripts" / fichier).read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and any(getattr(c, "id", "") == nom for c in n.targets):
            return n.value
    raise SystemExit(f"{nom} introuvable dans {fichier}")


packs = ast.literal_eval(affectation("site_blocks.py", "PACKS"))
veut([p[2] for p in packs] == PRIX, f"PACKS : prix {[p[2] for p in packs]}")
veut([p[5] for p in packs] == NB, "PACKS : nombres de publications")
veut(not CONCOURS.search(str(packs)), "PACKS parle encore de concours")

# TEXTES contient des f-chaînes : on lit les seules paires clé / chaîne littérale.
textes = affectation("accueil_site.py", "TEXTES")
vus = set()
for cle, val in zip(textes.keys, textes.values):
    langue = cle.value
    vus.add(langue)
    d = {k.value: v.value for k, v in zip(val.keys, val.values) if isinstance(v, ast.Constant)}
    for i, nb in enumerate(NB, 1):
        veut(re.fullmatch(rf"{nb} \S+", d.get(f"p{i}_ce", "")), f"{langue} p{i}_ce : {d.get(f'p{i}_ce')!r}")
    veut(not {"d2", "d3", "d4"} & set(d), f"{langue} : lignes d2 à d4 encore là")
    for k, v in d.items():
        veut(not CONCOURS.search(f"{k} {v}"), f"{langue} {k} parle de concours")
veut(vus == LANGUES, f"langues : {sorted(vus)}")

pages = {n: (SITE / n).read_text(encoding="utf-8") for n in ("annonceurs.html", "index.html", "merci.html")}
for nom, s in pages.items():
    m = CONCOURS.search(s)
    veut(not m, f"{nom} : « {s[max(0, m.start() - 40):m.end() + 40]} »" if m else "")
veut('href="jeux.html"' not in pages["index.html"], "index.html mène encore à jeux.html")
a = pages["annonceurs.html"]
grille = a.split('<div class="tarifs">', 1)[-1].split("</div><p", 1)[0]
veut(re.findall(r'class="tarif-prix">([^<]*)<', grille)[:4] == PRIX, "annonceurs.html : les quatre prix")
veut(not re.search(r'data-t="d[234]"', a), "annonceurs.html : lignes concours du tableau")
veut(not re.search(r"(?i)150 à 1 800|605 €|790 €|1 800 €", a), "annonceurs.html : un ancien prix reste")
veut("de 390 à 1 290 €" in a, "annonceurs.html : fourchette")
debut = a.split("<body", 1)[-1].split("<script>(function(){var T=", 1)
veut(len(debut) == 2 and '"stories_' not in debut[1].split("</script>", 1)[0], "annonceurs.html : table de langues")
j = (SITE / "jeux.html").read_text(encoding="utf-8")  # tâche 55 : redirection vers l'accueil
veut('http-equiv="refresh" content="0; url=/"' in j and 'rel="canonical" href="https://sailingmore.fr/"' in j
     and '<a href="/">' in j and not CONCOURS.search(j), "jeux.html n'est pas la redirection attendue")
veut("/jeux.html<" not in (SITE / "sitemap.xml").read_text(encoding="utf-8"), "sitemap.xml déclare encore jeux.html")
veut("k_jeux" not in pages["index.html"], "index.html : libellé « Jeux » encore dans la table des langues")

print("\n".join("ÉCART " + e for e in ecarts) if ecarts else "OK : 4 formules, 6 langues, 3 pages sans concours")
sys.exit(1 if ecarts else 0)
