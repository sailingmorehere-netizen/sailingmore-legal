"""Recette en lecture seule des comptes (GET uniquement) : python3 scripts/recette_comptes.py
À relancer après publication. Les parcours qui écrivent (inscription, connexion, Google, favoris, cookies) se font au navigateur."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import site_blocks  # noqa: E402

SITE = Path(__file__).resolve().parent.parent / "projets/sailingmore/site"
RACINE = "https://sailingmore.fr/"


def get(u):
    r = subprocess.run(["curl", "-s", "--max-time", "30", "-w", "\n%{http_code}", RACINE + u], capture_output=True)
    corps, code = r.stdout.rsplit(b"\n", 1)
    return code.decode(), corps


ecarts = []
for u, attendu in (("api/health.php", "200"), ("api/compte.php", "401"), ("api/favoris.php", "401"), ("api/export.php", "401"),
                   ("api/connexion.php", "405"), ("api/inscription.php", "405"), ("api/google-connexion.php", "405"), ("api/_compte.php", "403"),
                   ("api/sql/001_comptes.sql", "403"), ("donnees/", "403"), ("donnees/config.php", "403")):
    c, b = get(u)
    print(u, c, b[:80].decode("utf8", "replace") if u.startswith("api/") and c in ("200", "401", "405") else "")
    if c != attendu:
        ecarts.append(f"{u} : {c}, attendu {attendu}")

pages = [p[0] for p in site_blocks.MENU_PAGES] + list(site_blocks.PAGES_COMPTES) + [
    "mes-favoris.html", "confidentialite.html", "mentions-legales.html", "delete.html"]
pages = list(dict.fromkeys(p.lstrip("/") for p in pages))
codes = {p: get(p)[0] for p in pages}
print(len(pages), "pages ;", sum(c == "200" for c in codes.values()), "en 200")
ecarts += [f"{p} : {c}" for p, c in codes.items() if c != "200"]

for f in ("js/config.js", "js/comptes.js", "js/comptes-ui.js", "js/favoris.js", "js/favoris-ui.js"):
    c, b = get(f)
    egal = b == (SITE / f).read_bytes()
    print(f, c, "en ligne = copie" if egal else "en ligne ≠ copie")
    if not egal:
        ecarts.append(f"{f} : pas encore publié")

print("ÉCARTS :" if ecarts else "aucun écart")
for e in ecarts:
    print(" -", e)
