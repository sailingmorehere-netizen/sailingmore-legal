from pathlib import Path

def remplace(fichier, avant, apres, n=1):
    p = Path(fichier); s = p.read_text(encoding="utf-8")
    assert s.count(avant) == n, (fichier, avant[:70], s.count(avant))
    p.write_text(s.replace(avant, apres), encoding="utf-8")

F = "scripts/socle_seo.py"
# 1. titres : « Nom — stages de voile » plutôt que le nom seul
remplace(F, '''        if len(candidat) > maxi:
            break
        garde = candidat
    # Premier''', '''        if len(candidat) > maxi:
            # Rien d'autre que le nom : on essaie le segment suivant jusqu'à sa première virgule
            # (« École X — stages de voile » plutôt que « École X » tout court).
            debut = garde + morceaux[i] + morceaux[i + 1].split(",")[0]
            if i == 1 and "," in morceaux[i + 1] and len(debut) <= maxi:
                garde = debut
            break
        garde = candidat
    # Premier''')

# 2. descriptions : seulement de vrais paragraphes, jamais le titre, les étiquettes ni une redite
remplace(F, '''    texte = unescape(_texte_visible(html, 4000))
    phrases = [p.strip() for p in re.split(r"(?<=[.!?])\\s+", texte) if len(p.strip()) > 12]
    for phrase in phrases:
        if phrase[:40] in desc:
            continue
        candidat = f"{desc.rstrip()} {phrase}"''', '''    corps = re.sub(r"<(script|style|nav|header|footer)\\b.*?</\\1>", " ", html, flags=re.S | re.I)
    m = re.search(r"<main\\b[^>]*>(.*?)</main>", corps, re.S | re.I)
    paragraphes = re.findall(r"<p\\b[^>]*>(.*?)</p>", m.group(1) if m else corps, re.S | re.I)
    phrases = [p.strip() for bloc in paragraphes
               for p in re.split(r"(?<=[.!?])\\s+", _propre(unescape(_BALISES.sub(" ", bloc))))
               if len(p.strip()) > 12 and p.strip().endswith((".", "!", "?"))]
    for phrase in phrases:
        nue, deja = phrase.rstrip(".!? ").lower(), desc.rstrip(".!? ").lower()
        if nue in deja or deja in nue:
            continue
        fin = "" if desc.rstrip().endswith((".", "!", "?", "…")) else "."
        candidat = f"{desc.rstrip()}{fin} {phrase}"''')

# 3. og:locale au format langue_TERRITOIRE
remplace(F, '''IMAGE_DEFAUT = f"{SITE_URL}/og-image.jpg"
''', '''IMAGE_DEFAUT = f"{SITE_URL}/og-image.jpg"
LOCALES = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES",
           "pt": "pt_PT", "pl": "pl_PL"}
MEMOIRE = "dates-modif.json"  # publiée avec le site : une reconstruction ailleurs la retrouve
''')
remplace(F, '("property", "og:locale", langue.replace("-", "_")),',
         '("property", "og:locale", LOCALES.get(langue, langue.replace("-", "_"))),')
# image de partage : les réseaux n'affichent pas le SVG
remplace(F, 'if not src or src.startswith("data:"):',
         'if not src or src.startswith("data:") or src.split("?")[0].lower().endswith(".svg"):')

# 4. dates
s = Path(F).read_text(encoding="utf-8")
a = s.index("def _empreinte(")
b = s.index("def main(argv")
nouveau = '''def _empreinte(html: str) -> str:
    """Empreinte de ce que lit le visiteur : titre, description, texte et légendes d'images.

    Ni CSS, ni scripts, ni menu, ni pied, ni données structurées : un changement d'habillage ne
    doit pas redater 3 000 pages, et la date ne peut pas se dater elle-même."""
    titre = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    corps = re.search(r"<body\\b.*", html, re.S | re.I)
    corps = corps.group(0) if corps else html
    corps = re.sub(r"<!--.*?-->", " ", corps, flags=re.S)
    corps = re.sub(r"<(script|style|nav|header|footer)\\b.*?</\\1>", " ", corps, flags=re.S | re.I)
    legendes = re.findall(r'<img\\s[^>]*\\balt="([^"]*)"', corps, re.I)
    contenu = [titre.group(1) if titre else "", _meta(html, "description") or "",
               _BALISES.sub(" ", corps), *legendes]
    return hashlib.sha256(_propre(" ".join(contenu)).encode("utf-8")).hexdigest()[:16]


def _date_ecrite(html: str) -> str | None:
    ecrites = re.findall(r'"dateModified"\\s*:\\s*"(\\d{4}-\\d{2}-\\d{2}[^"]*)"', html)
    return max(ecrites) if ecrites else None


def _depuis_publie(rel: str, precedent: Path | None) -> dict | None:
    """Sans mémoire pour une page, la version déjà publiée en tient lieu : sa date et son contenu."""
    if precedent is None:
        return None
    try:
        ancien = (Path(precedent) / rel).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    ecrite = _date_ecrite(ancien)
    return {"empreinte": _empreinte(ancien), "date": ecrite, "v": 2} if ecrite else None


def dater(html: str, rel: str, memoire: dict | None, chemin: str) -> tuple[str, list[str], dict]:
    """Corrige une page et décide de sa date. `memoire` : son entrée dans la mémoire des dates.

    Page jamais vue : la date écrite par son générateur, sinon celle du fichier. Une entrée d'un
    ancien format (sans `v`) garde sa date : changer de calcul d'empreinte ne redate rien."""
    initiale = memoire["date"] if memoire else (
        _date_ecrite(html) or date.fromtimestamp(os.path.getmtime(chemin)).isoformat())
    neuf, corrections = reparer(html, rel, initiale)
    empreinte = _empreinte(neuf)
    date_maj = initiale
    if memoire and memoire.get("v") == 2 and empreinte != memoire["empreinte"] and initiale != JOUR:
        date_maj = JOUR
        neuf, _ = reparer(neuf, rel, date_maj)
    return neuf, corrections, {"empreinte": empreinte, "date": date_maj, "v": 2}


def lire_dates(site: Path) -> dict:
    for nom in (MEMOIRE, ".dates-modif.json"):  # le second : format du 30/11/2026, repris une fois
        try:
            return json.loads((Path(site) / nom).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return {}


def passer(racine: Path = SITE, ecrire: bool = True, filtre: str = "", limite: int = 0,
           verbeux: bool = False, precedent: Path | None = None) -> dict:
    """Passe toutes les pages du site. Rend un compte-rendu ; n'écrit que si `ecrire`.

    `precedent` : dossier de la version publiée, consulté pour les pages absentes de la mémoire."""
    dates = lire_dates(racine)
'''
reste = s[s.index('    bilan = {"vues"', a):b]
reste = reste.replace("        memoire = dates.get(rel)\n",
                      "        memoire = dates.get(rel) or _depuis_publie(rel, precedent)\n")
reste = reste.replace('(Path(racine) / ".dates-modif.json").write_text(', '(Path(racine) / MEMOIRE).write_text(')
Path(F).write_text(s[:a] + nouveau + reste + s[b:], encoding="utf-8")
remplace(F, '''dans `site/.dates-modif.json` : sans ce garde-fou''', '''dans `site/dates-modif.json` (publiée avec le site ; à défaut, la page
  déjà publiée sert de mémoire) : sans ce garde-fou''')

# 5. accueil_site : socle après la dernière écriture de page, sitemap après le socle
G = "scripts/accueil_site.py"
s = Path(G).read_text(encoding="utf-8")
a = s.index("    # Le sitemap est reconstruit ici, après toutes les pages")
b = s.index("    # Le flux RSS lit les pages qui viennent", a)
sitemap = s[a:b]
s = s[:a] + s[b:]
a = s.index("    # Socle SEO, en dernier (30/11/2026)")
b = s.index("    # Famille « Les autres glisses »", a)
s = s[:a] + s[b:]
socle = '''    # Socle SEO, après la dernière écriture de page (30/11/2026) : vingt-cinq générateurs écrivent
    # leur propre <head> ; cette passe tient l'invariant (titre, description, partage, date) pour
    # toutes les pages, présentes et futures ; elle est idempotente.
    try:
        import socle_seo
        _socle = socle_seo.passer(SITE, precedent=SORTIE)
        print(f"socle SEO : {_socle['touchees']} page(s) corrigée(s) sur {_socle['vues']}")
    except Exception as e:  # noqa: BLE001
        print(f"socle SEO non passé : {e}")
'''
repere = '    print(f"site écrit dans {SITE} — '
assert s.count(repere) == 1
s = s.replace(repere, socle + sitemap.replace("# Le sitemap est reconstruit ici, après toutes les pages",
              "# Le sitemap est reconstruit ici, après le socle SEO dont il lit les dates") + repere)
Path(G).write_text(s, encoding="utf-8")
remplace(G, '"confidentialite.html", "delete.html", "sitemap.xml", "feed.xml",',
         '"confidentialite.html", "delete.html", "sitemap.xml", "feed.xml",\n'
         '                         "dates-modif.json",  # mémoire du socle SEO : publiée pour survivre à une reconstruction ailleurs')

# 6. sitemap : lastmod = la même date que dateModified
H = "scripts/sitemap_site.py"
remplace(H, '''def _images(x: str)''', '''def _dates(site: Path) -> dict:
    """Les dates du socle SEO : `lastmod` et `dateModified` disent la même chose."""
    try:
        return json.loads((site / "dates-modif.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _lastmod(p: Path, rel: str, dates: dict) -> str:
    if rel in dates:
        return dates[rel]["date"][:10]
    return datetime.fromtimestamp(p.stat().st_mtime).date().isoformat()


def _images(x: str)''')
remplace(H, "import re\nimport sys\n", "import json\nimport re\nimport sys\n")
remplace(H, '''    lignes = []
''', '''    lignes = []
    dates = _dates(site)
''')
remplace(H, '''        lm = datetime.fromtimestamp(p.stat().st_mtime).date().isoformat()
        lignes.append''', '''        lm = _lastmod(p, nom, dates)
        lignes.append''')
remplace(H, '''    urls = []
''', '''    urls = []
    dates = _dates(site)
''')
remplace(H, '''            lm = datetime.fromtimestamp(p.stat().st_mtime).date().isoformat()
        except''', '''            lm = _lastmod(p, f"ports/{p.name}", dates)
        except''')
remplace(H, "- `lastmod` = date de modification du fichier, jamais la date du jour ;",
         "- `lastmod` = date du socle SEO (`dates-modif.json`), à défaut celle du fichier ;")
