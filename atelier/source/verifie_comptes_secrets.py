#!/usr/bin/env python3
"""Contrôle statique de l'API des comptes : en-têtes, secrets hors /www, .htaccess. Lecture seule.
Ne remplace ni l'exécution PHP ni la mesure en ligne."""
import fnmatch
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "projets/sailingmore/site"
API = SITE / "api"
EN_TETES = ("Content-Type: application/json", "Cache-Control: no-store", "X-Content-Type-Options: nosniff")
trous = []


def verifie(ok, texte):
    print(("OK    " if ok else "TROU  ") + texte)
    if not ok:
        trous.append(texte)


socle = (API / "_compte.php").read_text()
for page in sorted(API.glob("[!_]*.php")):
    code = page.read_text()
    if re.search(r"require(_once)? __DIR__ \. '/_compte\.php'", code):
        code += socle
    manquants = [e for e in EN_TETES if e not in code]
    verifie(not manquants, f"{page.name} : trois en-têtes PHP {manquants or ''}")

ht = (API / ".htaccess").read_text()
verifie('Header always set Referrer-Policy "same-origin"' in ht, "api/.htaccess : Referrer-Policy same-origin")
motif = re.search(r'<FilesMatch "(.+)">', ht).group(1)
for nom in ("_compte.php", "_courriel.php", "config.php", "smtp.json", "poivre.key", ".env", "base.sql"):
    verifie(re.search(motif, nom) is not None, f"api/.htaccess refuse {nom}")
for page in sorted(API.glob("[!_]*.php")):
    verifie(re.search(motif, page.name) is None, f"api/.htaccess laisse passer {page.name}")

interdits = ("config*.php", "smtp.json", "*.key", ".env", "*.sql", "*.pem")
# Exception : les migrations de schéma (api/sql/*.sql) n'ont aucun secret ; le .htaccess de api/ les refuse en HTTP (contrôlé plus bas).
presents = [str(p.relative_to(SITE)) for p in SITE.rglob("*")
            if p.is_file() and any(fnmatch.fnmatch(p.name, m) for m in interdits)
            and not (p.suffix == ".sql" and p.parent == API / "sql")]
for sql in sorted((API / "sql").glob("*.sql")):
    verifie(re.search(motif, sql.name) is not None, f"api/.htaccess refuse la migration {sql.name} en HTTP")
verifie(not presents, f"aucun fichier de secrets dans le dossier web {presents or ''}")

# Mot de passe écrit en dur : affectation littérale à une clé ou variable de mot de passe.
dur = re.compile(r"""(?i)(['"](pass|password|motdepasse|mot_de_passe|client_secret)['"]\s*=>|\$(pass|password|motdepasse)\s*=)\s*['"][^'"]{4,}['"]""")
en_dur = [str(p.relative_to(SITE)) for p in SITE.rglob("*.php")
          for ligne in p.read_text(errors="replace").splitlines()
          if dur.search(ligne) and not ligne.lstrip().startswith(("//", "*", "#"))]
verifie(not en_dur, f"aucun mot de passe en dur dans les PHP {en_dur or ''}")

print(f"{len(trous)} trou(s)")
sys.exit(1 if trous else 0)
