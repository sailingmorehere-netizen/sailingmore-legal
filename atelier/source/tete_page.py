#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tête de page unique : le document D5 entier (`document()`), puis langue, canonical, hreflang,
image de partage (tâche 70, 02/12/2026 ; socle D5, tâche 49).

Une page D5 ne réécrit jamais `<!doctype html>` … `<body>` : elle appelle `document()`.

Une seule source pour les balises de langue du site. Les générateurs écrivent leur page en français ;
`passer(site)` — dernière écriture avant le sitemap, appelée par `accueil_site.sortir_le_site` —
pose sur chacune des pages indexables de `PAGES` :

- `<html lang>`, `<link rel="canonical">` absolu, `og:url`, `og:locale`, `og:image` absolue ;
- les 7 balises `hreflang` réciproques : fr, de, en, es, it, pt + x-default (= français) ;
- une page physique par langue : `/de/…`, `/en/…`, `/es/…`, `/it/…`, `/pt/…`, écrite à la même passe
  que le français, avec son `lang` et son canonical propres. Les textes de toutes les langues sont déjà
  dans le HTML : la page `/de/` ne change que la langue retenue (attribut `data-sm-page-langue` lu par
  le détecteur, `site_blocks.script_langue`). `?lang=xx` reste servi : le `.htaccess` réécrit en interne
  `/page?lang=de` vers `/de/page` (aucune redirection, aucun 404).

Les pages `noindex` n'en reçoivent aucune : ni hreflang, ni copie, ni entrée de sitemap.
Les fiches de ports et les stories gardent `ports_i18n` (autre source, autre forme d'adresse).

    python3 scripts/tete_page.py          # passe sur la copie de travail et rend le compte
"""
from __future__ import annotations

import importlib.util
import os
import re
import sys
from html import escape, unescape
from pathlib import Path

URL = "https://sailingmore.fr"
LANGUES = ["fr", "de", "en", "es", "it", "pt"]      # langues servies (= site_blocks.LANGUES_PRETES)
AUTRES = [l for l in LANGUES if l != "fr"]
LOCALES = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES", "pt": "pt_PT"}
IMAGE_DEFAUT = f"{URL}/og-image.jpg"
SITE = Path(__file__).resolve().parent.parent / "projets" / "sailingmore" / "site"

# Pages indexables à six langues. `index.html` → « / ». Liste unique, lue aussi par sitemap_site.
PAGES = ["index.html", "cours.html", "references.html", "lexique.html", "regles-de-course.html",
         "regates.html", "stages.html", "ecoles.html", "comparatif-stages.html",
         "team-building.html", "comparatif-team-building.html", "carte.html", "simulateur.html",
         "boat-diagram.html", "bateaux/index.html", "chants-de-marin.html", "securite-obligatoire.html",
         "annonceurs.html", "bourse-equipiers.html", "qui-sommes-nous.html",
         "mentions-legales.html", "confidentialite.html", "delete.html"]

_NOINDEX = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', re.I)
_MARQUE = ("<!--sm-tete-->", "<!--/sm-tete-->")


def chemin_url(chemin: str) -> str:
    """`index.html` → « », `bateaux/index.html` → `bateaux/`, le reste tel quel."""
    if chemin == "index.html":
        return ""
    return chemin[:-len("index.html")] if chemin.endswith("/index.html") else chemin


def url_langue(chemin: str, langue: str) -> str:
    """Adresse absolue d'une page dans une langue : l'adresse nue pour le français (et x-default),
    `<adresse>?lang=xx` pour les autres. Une seule page physique par adresse (décision de Nicolas)."""
    base = f"{URL}/{chemin_url(chemin)}"
    return base if langue == "fr" else f"{base}?lang={langue}"


def hreflangs(chemin: str) -> str:
    """Les 7 balises réciproques : identiques sur la page et sur chacune de ses copies."""
    lignes = [f'<link rel="alternate" hreflang="{l}" href="{url_langue(chemin, l)}">' for l in LANGUES]
    lignes.append(f'<link rel="alternate" hreflang="x-default" href="{url_langue(chemin, "fr")}">')
    return "".join(lignes)


def tete_page(langue: str, chemin: str, indexable: bool, titre: str = "", description: str = "",
              image: str = "") -> str:
    """LA fonction de tête de page. Rend le bloc de balises de langue à poser avant `</head>`.

    - indexable : canonical absolu de la langue, 7 hreflang, `og:url`, `og:locale`, `og:image`
      (+ `og:title` / `og:description` si fournis) ;
    - non indexable : `robots noindex`, rien d'autre — ni canonical, ni hreflang."""
    if not indexable:
        return f'{_MARQUE[0]}<meta name="robots" content="noindex">{_MARQUE[1]}'
    canon = url_langue(chemin, "fr")      # le canonical est toujours l'adresse nue
    image = image or IMAGE_DEFAUT
    if not image.startswith(("http://", "https://")):
        image = f"{URL}/{image.lstrip('/')}"
    b = [_MARQUE[0], f'<link rel="canonical" href="{canon}">', hreflangs(chemin),
         f'<meta property="og:url" content="{canon}">',
         f'<meta property="og:locale" content="{LOCALES.get(langue, langue)}">',
         f'<meta property="og:image" content="{escape(image)}">']
    if titre:
        b.append(f'<meta property="og:title" content="{escape(titre)}">')
    if description:
        b.append(f'<meta property="og:description" content="{escape(description)}">')
    b.append(_MARQUE[1])
    return "".join(b)


# ------------------------------------------------------------------ la peau et le document

_PEAU = None


def peau():
    """Le module `projets/sailingmore/peau_d5.py`, chargé par son chemin : un homonyme présent sur
    `sys.path` ne peut pas prendre sa place."""
    global _PEAU
    if _PEAU is None:
        racines = [os.environ.get("SITE_ROOT"), Path(__file__).resolve().parent.parent, "/opt/data"]
        chemins = [Path(r) / "projets/sailingmore/peau_d5.py" for r in racines if r]
        chemin = next((c for c in chemins if c.is_file()), None)
        if chemin is None:
            raise FileNotFoundError("peau_d5.py introuvable : " + ", ".join(map(str, chemins)))
        spec = importlib.util.spec_from_file_location("sailingmore_peau_d5", chemin)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _PEAU = module
    return _PEAU


def document(chemin: str, titre: str, description: str, corps: str, *, donnees: str = "",
             verification: str = "", css: str = "", image: str = IMAGE_DEFAUT, image_alt: str = "Sailing More",
             type_og: str = "website", indexable: bool = True) -> str:
    """LA page D5 entière, de `<!doctype html>` à `</html>`.

    `chemin` : relatif à la racine du site. `corps` : ce qui va dans `<body>`, sans le sprite (posé ici,
    une fois). `donnees` : le JSON-LD. `verification` : le bloc Search Console. `css` : les seules règles
    propres au parti de la page, ajoutées à la feuille de la peau (qui est française à la source ; les
    autres langues sont posées par `appliquer`)."""
    import site_blocks  # noqa: PLC0415
    P = peau()
    haut = "../" * chemin.count("/")
    t, d = escape(titre), escape(description)
    html = f"""<!doctype html>
<!-- © 2026 Sailing More — tous droits réservés. All rights reserved. -->
<html lang="fr" {P.REPERE}>
<head>{verification}<!--langue-debut-->{site_blocks.script_langue()}<!--langue-fin-->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{P.MARQUE_D5}
<title>{t}</title>
<meta name="description" content="{d}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
{donnees}
<meta property="og:type" content="{type_og}">
<meta property="og:site_name" content="Sailing More">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{escape(image_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image}">
<meta name="theme-color" content="{P.VALEURS["blanc"]}">
<link rel="icon" href="{haut}favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="{haut}icon-512.png" sizes="512x512" type="image/png">
<link rel="apple-touch-icon" href="{haut}icon-180.png">
<link rel="alternate" type="application/rss+xml" title="Sailing More" href="{URL}/feed.xml">
<style id="peau-d5">{P.CSS}{css}</style>
</head>
<body>
{P.SPRITE}
{corps}
</body>
</html>
"""
    return appliquer(html, chemin, indexable=indexable)


# ------------------------------------------------------------------ une page

def _meta(html: str, nom: str) -> str:
    m = (re.search(r'<meta\s+(?:property|name)="%s"\s+content="([^"]*)"' % re.escape(nom), html, re.I)
         or re.search(r'<meta\s+content="([^"]*)"\s+(?:property|name)="%s"' % re.escape(nom), html, re.I))
    return unescape(m.group(1)) if m else ""


def _absolus(html: str) -> str:
    """Les liens relatifs d'une copie `/de/…` deviennent absolus depuis la racine (le fichier est un niveau plus bas)."""
    def rempl(m):
        v = m.group(3)
        if re.match(r"(?:[a-z][a-z0-9+.-]*:|/|#|\?|\{|\$|<)", v, re.I) or not v:
            return m.group(0)
        return f'{m.group(1)}{m.group(2)}="/{v}"'
    return re.sub(r'(\s)(href|src|action|poster|data-src)="([^"]*)"', rempl, html)


def appliquer(html: str, chemin: str, langue: str = "fr", indexable: bool = True) -> str:
    """Pose la tête de langue sur le HTML d'une page. Idempotent. `chemin` : relatif à la racine du site."""
    if "</head>" not in html:
        return html
    # 1. ce que la page avait : canonical, hreflang (sauf `br`, propre au chants), ancien bloc, og:url/locale
    html = re.sub(re.escape(_MARQUE[0]) + r".*?" + re.escape(_MARQUE[1]), "", html, flags=re.S)
    html = re.sub(r'<link\s+rel="canonical"[^>]*>', "", html, flags=re.I)
    html = re.sub(r'<link\s+rel="alternate"\s+hreflang="(?!br")[^"]*"[^>]*>', "", html, flags=re.I)
    html = re.sub(r'<meta\s+property="og:(?:url|locale)"[^>]*>', "", html, flags=re.I)
    titre = _meta(html, "og:title")
    desc = _meta(html, "og:description") or _meta(html, "description")
    image = _meta(html, "og:image")
    if image:
        html = re.sub(r'<meta\s+property="og:image"\s+content="[^"]*"\s*/?>', "", html, count=1, flags=re.I)
    # 2. la balise lang
    html = re.sub(r'(<html\b[^>]*?)\s+lang="[^"]*"', r"\1", html, count=1, flags=re.I)
    html = re.sub(r"<html\b", f'<html lang="{langue}"' + (f' data-sm-page-langue="{langue}"' if langue != "fr" else ""),
                  html, count=1, flags=re.I)
    if langue != "fr":
        html = html.replace('"inLanguage":"fr"', f'"inLanguage":"{langue}"').replace('"inLanguage": "fr"', f'"inLanguage": "{langue}"')
        html = _absolus(html)
    # 3. le bloc
    bloc = tete_page(langue, chemin, indexable, titre, desc, image)
    return re.sub(r"</head>", lambda m: bloc + "</head>", html, count=1, flags=re.I)


# ------------------------------------------------------------------ le site

def pages_indexables(site: Path = SITE) -> list[str]:
    """Pages indexables qui publient les six langues : `PAGES`, plus toute page de la racine ou du lexique
    qui porte le détecteur de langue (`smLangue`). Les `noindex`, les fichiers `_xxx` et 404 en sont exclus.
    La liste unique du sitemap multilingue."""
    noms = list(PAGES)
    for f in sorted(site.glob("*.html")) + sorted((site / "lexique").glob("*.html")):
        r = f.relative_to(site).as_posix()
        if r in noms or f.name.startswith("_") or f.name == "404.html":
            continue
        texte = f.read_text(encoding="utf-8", errors="ignore")
        # `sm-langue-fixe` : un fichier par langue (permis en Europe), sa tête est posée par son générateur
        if "smLangue" in texte and 'name="sm-langue-fixe"' not in texte:
            noms.append(r)
    return [p for p in noms if (site / p).is_file() and not _cours_par_langue(site, p)
            and not _NOINDEX.search((site / p).read_text(encoding="utf-8"))]


def _cours_par_langue(site: Path, chemin: str) -> bool:
    """Les cours découpés ont un fichier par langue (`cours-x.html`, `cours-x-de.html`) et leurs propres
    canonical et hreflang, posés par `decoupe_cours` : les récrire en `?lang=xx` faisait annoncer à la
    page allemande qu'elle était la française. Les pages de section (un seul fichier) restent ici."""
    if not (chemin.startswith("cours") and chemin.endswith(".html")):
        return False
    base = re.sub(r"-(?:%s)$" % "|".join(AUTRES), "", chemin[:-len(".html")])
    return all((site / f"{base}-{l}.html").is_file() for l in AUTRES)


def passer(site: Path = SITE) -> dict:
    """Pose la tête de langue sur place. Aucune copie `/de/` : une adresse, une page."""
    n = 0
    for p in pages_indexables(site):
        f = site / p
        f.write_text(appliquer(f.read_text(encoding="utf-8"), p, "fr"), encoding="utf-8")
        n += 1
    return {"pages": n, "copies": 0}


if __name__ == "__main__":
    print(passer(SITE))
