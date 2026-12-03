"""Tâche 50 (cas de régate, A + D) — contrôle en bibliothèque standard. N'écrit rien dans le site."""
import ast
import inspect
import py_compile
import re
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent.parent
SITE = ICI / "projets/sailingmore/site"
sys.path.insert(0, str(ICI / "scripts"))
ok = True


def verdict(nom, cond, detail=""):
    global ok
    ok = ok and bool(cond)
    print(("OK    " if cond else "ÉCHEC ") + nom + (" — " + str(detail) if detail else ""))


with tempfile.TemporaryDirectory() as d:
    for n in ("cas_page", "cours_page", "accueil_site", "sitemap_site", "atelier_pousser"):
        try:
            py_compile.compile(str(ICI / f"scripts/{n}.py"), cfile=f"{d}/{n}.pyc", doraise=True)
            verdict(f"py_compile {n}", True)
        except py_compile.PyCompileError as ex:
            verdict(f"py_compile {n}", False, ex)

import cas_page  # noqa: E402

donnees = cas_page.charger()
verdict("JSON des cas accepté (six langues, références)", not cas_page.verifier(donnees), cas_page.verifier(donnees)[:3])
page = SITE / "library/race-situations/index.html"
h = page.read_text(encoding="utf-8")
statique = re.sub(r"<script\b.*?</script>", "", h, flags=re.S)
verdict("frise : 4 lignes hors script", statique.count('<li class="rang') == 4, statique.count('<li class="rang'))
verdict("cartes = cas du JSON", statique.count('class="carte"') == len(donnees["cas"]), statique.count('class="carte"'))
ordre = [statique.find(x) for x in ('id="seq"', 'id="liste-cas"', 'id="pav"')]
verdict("ordre : frise, cartes, préparatoires", -1 not in ordre and ordre == sorted(ordre), ordre)
# La barre commune a ses propres temporisations : on juge le script et le style écrits par la page.
verdict("aucun script d'horloge (script de la page)",
        all(x not in cas_page.JS + cas_page.CSS for x in ("setInterval", "setTimeout", "Date(")) and "hcours" not in h)
# Lu sans importer : le module lit un jeton dès l'import.
arbre = ast.parse((ICI / "scripts/atelier_pousser.py").read_text(encoding="utf-8"))
source = next(ast.literal_eval(n.value) for n in arbre.body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SOURCE")
verdict("atelier : cas_page.py et cas-de-regate.json voyagent", {"cas_page.py", "cas-de-regate.json"} <= source)
c = ICI / "scripts/cours_page.py"
verdict("critère de la tâche (cours_page.py > 1500 o)", c.exists() and c.stat().st_size > 1500, c.stat().st_size)
verdict("barre et bandeau", '<header class="entete">' in h and "construction" in h.lower())
corps = lambda t: t[t.index('<ol class="frise"'):t.index("</main>")]
verdict("disque = générateur actuel (frise, cartes, préparatoires)", corps(h) == corps(cas_page.page(donnees)))

import accueil_site  # noqa: E402
import sitemap_site  # noqa: E402

nom = "library/race-situations/index.html"
try:
    liste = [str(x) for x in accueil_site.fichiers_a_publier()]
    verdict("fichiers_a_publier() contient la page", any(x.endswith(nom) for x in liste), len(liste))
except Exception as ex:  # la raison est affichée
    verdict("fichiers_a_publier()", False, repr(ex))
verdict("sitemap_site.PAGES déclare la page", nom in sitemap_site.PAGES, "fusionner" + str(inspect.signature(sitemap_site.fusionner)))
sm = (SITE / "sitemap.xml").read_text(encoding="utf-8")
verdict("sitemap.xml de la copie", "/library/race-situations/" in sm)

for s in ("", "-en", "-de", "-it", "-es", "-pt"):
    c = (SITE / f"cours-regate-le-depart-et-le-parcours{s}.html").read_text(encoding="utf-8")
    nu = re.sub(r"<script\b.*?</script>", "", c, flags=re.S)
    m = re.search(r'<div class="hcours".*?</ol>', nu, re.S)
    verdict(f"cours {s or '-fr'} : horloge à 5:00, 4 repères, bouton caché sans script",
            m and 'class="grand">5:00<' in m.group(0)
            and all(f"<b>{x}</b>" in m.group(0) for x in ("5:00", "4:00", "1:00", "0:00"))
            and 'class="rejouer" hidden' in nu)

print("node :", shutil.which("node"))
for url in ("https://sailingmore.fr/library/race-situations/", "https://sailingmore.fr/cours-regate-le-depart-et-le-parcours.html",
            "https://sailingmore.fr/sitemap.xml"):
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            t = r.read().decode("utf-8", "replace")
        print("EN LIGNE", r.status, url, "frise" if 'id="seq"' in t and 'class="rang' in t else "",
              "horloge" if 'class="hcours"' in t else "", "déclarée" if "/library/race-situations/" in t else "")
    except Exception as ex:
        print("EN LIGNE ?", url, repr(ex))
print("TOUT OK" if ok else "DES ÉCHECS")
sys.exit(0 if ok else 1)
