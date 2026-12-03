"""Tâche 85 : branche la peau D5 sur les générateurs des ports. Chaque remplacement doit trouver sa cible."""
import re
from pathlib import Path

S = Path(__file__).resolve().parent


def change(nom, avant, apres, n=1):
    f = S / nom
    t = f.read_text(encoding="utf-8")
    assert t.count(avant) >= 1, (nom, avant[:60])
    f.write_text(t.replace(avant, apres, n), encoding="utf-8")


# --- ports_fiches : racine déduite du script, gabarits habillés, feuille tirée du socle
change("ports_fiches.py", 'RACINE = Path("/opt/data")', "RACINE = Path(__file__).resolve().parents[1]")
change("ports_fiches.py", 'Path("/opt/data/cache/scratch/ports-essai")', 'RACINE / "cache/scratch/ports-essai"')
change("ports_fiches.py", 'contenu = page_fiche(p, v[i], par_pays, textes)',
       'contenu = peau_d5_ports.habiller(page_fiche(p, v[i], par_pays, textes), f"ports/{rel}")')
change("ports_fiches.py", '(cible / "fiches.css").write_text(CSS, encoding="utf-8")',
       '(cible / "fiches.css").write_text(peau_d5_ports.feuille(), encoding="utf-8")')
change("ports_fiches.py", '(cible / "index.html").write_text(page_index(lieux, par_pays), encoding="utf-8")',
       '(cible / "index.html").write_text(peau_d5_ports.habiller(page_index(lieux, par_pays), "ports/index.html"),\n'
       '                                         encoding="utf-8")')
f = S / "ports_fiches.py"
t = f.read_text(encoding="utf-8")
t, n = re.subn(r'\nCSS = (?:"""|\'\'\').*?(?:"""|\'\'\')\n', "\n", t, count=1, flags=re.S)
assert n == 1, "CSS"
f.write_text(t, encoding="utf-8")
change("ports_fiches.py", "from pathlib import Path\n",
       "from pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parent))\n"
       "import peau_d5_ports  # noqa: E402  (la peau D5 de la famille, tâche 85)\n")

# --- ports_escale
change("ports_escale.py", 'sys.path.insert(0, "/opt/data/scripts")', "sys.path.insert(0, str(Path(__file__).resolve().parent))")
change("ports_escale.py", "import ports_fiches as pf  # mêmes noms de pays, même slug, même lecture des fiches\n",
       "import ports_fiches as pf  # mêmes noms de pays, même slug, même lecture des fiches\nimport peau_d5_ports\n")
change("ports_escale.py", 'RACINE = Path("/opt/data")', "RACINE = Path(__file__).resolve().parents[1]")
change("ports_escale.py", '(SORTIE / "escale.html").write_text(PAGE, encoding="utf-8")',
       '(SORTIE / "escale.html").write_text(peau_d5_ports.habiller(PAGE, "ports/escale.html"), encoding="utf-8")')
f = S / "ports_escale.py"
t = f.read_text(encoding="utf-8")
t, n = re.subn(r"<style>\n.*?</style>\n", "", t, count=1, flags=re.S)
assert n == 1, "style escale"
f.write_text(t, encoding="utf-8")

# --- _generer_ports (ports.html) et son bloc statique
change("_generer_ports.py", "page = ports_html_statique.poser(page)\n",
       "page = ports_html_statique.poser(page)\nimport peau_d5_ports  # tâche 85 : la peau D5 de la famille\n"
       "page = peau_d5_ports.habiller(page, 'ports.html')\n")
f = S / "ports_html_statique.py"
t = f.read_text(encoding="utf-8")
t, n = re.subn(r"""f'\{DEBUT\}<section id="ports-statique" style="[^"]*">'""", """f'{DEBUT}<section id="ports-statique">'""", t)
assert n == 1, "section"
t, n = re.subn(r"""<table style=\\"[^"]*\\"><caption style=\\"[^"]*\\">""", "<table><caption>", t)
assert n == 1, "table"
t, n = re.subn(r"""\n            f"<style>#ports-statique th.*?\n            f"</section>\{FIN\}"\)""",
               """\n            f"</section>{FIN}")""", t, flags=re.S)
assert n == 1, "style statique"
f.write_text(t, encoding="utf-8")

# --- ports_i18n : sur une fiche en D5, bandeau habillé par le socle et couche posée sous la barre
change("ports_i18n.py", 'page = re.sub(r"<body[^>]*>", lambda m: m.group(0) + _bloc(avis + selecteur()), page, count=1)',
       'ancre = r"<body[^>]*>"\n'
       '    if g != "story" and peau_d5_ports.MARQUE in page:       # D5 : la barre d\'abord, le bandeau habillé par le socle\n'
       '        avis = peau_d5_ports.sans_style_avis(avis)\n'
       '        ancre = r\'<header class="entete">.*?</header>\'\n'
       '    page = re.sub(ancre, lambda m: m.group(0) + _bloc(avis + selecteur()), page, count=1, flags=re.S)')
change("ports_i18n.py", "import ports_i18n_textes as TX  # noqa: E402\n",
       "import peau_d5_ports  # noqa: E402\nimport ports_i18n_textes as TX  # noqa: E402\n")
change("ports_i18n.py", '"NM", "VHF",', '"NM", "VHF", "Sailing", "More", "© 2026 Sailing More",')
change("peau_d5_ports.py", "_cache: dict = {}", "MARQUE = tete_page.peau().MARQUE_D5\n_cache: dict = {}")

# --- les textes de la barre et du pied du socle, dans les cinq autres langues (en | de | it | es | pt)
BARRE = """
# La barre et le pied D5 (tâche 85).
FIXES.update(_t(\"\"\"
Sailing More, retour à l’accueil|Sailing More, back to the home page|Sailing More, zurück zur Startseite|Sailing More, torna alla pagina iniziale|Sailing More, volver al inicio|Sailing More, voltar ao início
Toutes les pages du site|All pages of the site|Alle Seiten der Website|Tutte le pagine del sito|Todas las páginas del sitio|Todas as páginas do site
Stages de voile|Sailing courses|Segelkurse|Corsi di vela|Cursos de vela|Cursos de vela
Team building à la voile|Sailing team building|Teambuilding unter Segeln|Team building in barca a vela|Team building a vela|Team building à vela
Comparatif team building|Team building comparison|Teambuilding im Vergleich|Confronto team building|Comparativa de team building|Comparação de team building
Calendrier des régates|Regatta calendar|Regattakalender|Calendario delle regate|Calendario de regatas|Calendário de regatas
Cours théoriques|Theory lessons|Theoriekurse|Lezioni di teoria|Clases teóricas|Aulas teóricas
Références|References|Nachschlagewerke|Riferimenti|Referencias|Referências
Permis en Europe|Boating licences in Europe|Bootsführerscheine in Europa|Patenti nautiche in Europa|Titulaciones náuticas en Europa|Cartas náuticas na Europa
Bourse aux équipiers|Crew finder|Crewbörse|Cerca equipaggio|Bolsa de tripulantes|Bolsa de tripulantes
Bateaux|Boats|Boote|Barche|Barcos|Barcos
Lexique|Glossary|Lexikon|Glossario|Léxico|Léxico
Ports du monde|Ports of the world|Häfen der Welt|Porti del mondo|Puertos del mundo|Portos do mundo
Chants de marins|Sea shanties|Seemannslieder|Canti marinareschi|Canciones marineras|Cantigas de marinheiros
Annonceurs|Advertisers|Werbepartner|Inserzionisti|Anunciantes|Anunciantes
Qui sommes-nous ?|About us|Über uns|Chi siamo|Quiénes somos|Quem somos
Stages · Courses|Courses|Segelkurse|Corsi|Cursos|Cursos
Régates · Regattas|Regattas|Regatten|Regate|Regatas|Regatas
Cours · Lessons|Lessons|Unterricht|Lezioni|Clases|Aulas
Règles · Rules|Rules|Regeln|Regole|Reglas|Regras
Lexique · Glossary|Glossary|Lexikon|Glossario|Léxico|Léxico
Mentions légales · Legal notice|Legal notice|Impressum|Note legali|Aviso legal|Aviso legal
Confidentialité · Privacy|Privacy|Datenschutz|Privacy|Privacidad|Privacidade
Suppression de données · Data deletion|Data deletion|Datenlöschung|Cancellazione dei dati|Eliminación de datos|Eliminação de dados
\"\"\"))
"""
f = S / "ports_i18n_textes.py"
t = f.read_text(encoding="utf-8")
i = t.index("DIRECTIONS = _t(")
f.write_text(t[:i] + BARRE.lstrip("\n") + "\n" + t[i:], encoding="utf-8")
change("ports_i18n_textes.py", "MOTIFS = [", "MOTIFS = [\n    _r(r\"^Les (\\d+) chants$\", \"The {1} songs\", \"Die {1} Lieder\", \"I {1} canti\", \"Las {1} canciones\", \"As {1} cantigas\"),")

# --- reconstruction du site : la passe de la famille, avec les autres
change("accueil_site.py", "    # Le sitemap est reconstruit ici, après le socle SEO dont il lit les dates",
       "    # Design D5 de la famille `ports` (tâche 85) : pages d'avant la bascule, et pied © reposé par les passes.\n"
       "    try:\n"
       "        import peau_d5_ports\n"
       "        print(f\"ports en D5 : {peau_d5_ports.passer(SITE)}\")\n"
       "    except Exception as e:  # noqa: BLE001\n"
       "        print(f\"ports en D5 non posé : {e}\")\n"
       "    # Le sitemap est reconstruit ici, après le socle SEO dont il lit les dates")
print("générateurs branchés")
