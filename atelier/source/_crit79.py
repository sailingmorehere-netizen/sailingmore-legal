import json, re, sys
from pathlib import Path
t = Path(__file__).resolve().parent.parent.joinpath("projets/sailingmore/site/qui-sommes-nous.html").read_text(encoding="utf-8")
ok = True
def c(nom, cond):
    global ok
    print(("OK  " if cond else "KO  ") + nom); ok &= bool(cond)
c("pas de Rolle / moniteur / club", not re.search(r"Rolle|moniteur|club nautique", t, re.I))
c("phrase d'ouverture exacte", "Sailing More est une plateforme d'échange et d'information pour les passionnés de voile : le calendrier des régates d'Europe, les stages des écoles, les ports et le vocabulaire du bord au même endroit — et chaque épreuve mène à l'école où apprendre, au port où dormir." in t)
for x in ("920", "725", "63", "505"): c("chiffre " + x, x in t)
c("18 417", "18 417" in t)
c("title/description/canonique", all(k in t for k in ("<title>", 'name="description"', 'rel="canonical"')))
m = re.search(r'<script type="application/ld\+json">(.*?)</script>', t)
g = json.loads(m.group(1))["@graph"]
types = [n["@type"] for n in g]
c("JSON-LD Organization+ContactPoint", "Organization" in types and any("contactPoint" in n for n in g))
c("six langues", all(f'data-l="{l}"' in t for l in "fr en de it es pt".split()))
c("formulaire: nom, email, message, case anti-robot", all(f'name="{k}"' in t for k in ("nom", "email", "message", "robot")))
c("lien mail sur le nom", 'class="nom-mail"' in t)
sys.exit(0 if ok else 1)
