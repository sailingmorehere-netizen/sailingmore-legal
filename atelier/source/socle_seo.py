#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Socle SEO : la dernière passe de `sortir_le_site`, un seul endroit pour la tête de page.

Vingt-cinq générateurs écrivent chacun leur `<head>`. Mesure du 30/11/2026 sur les pages en
ligne : 1 498 titres hors longueur, 1 512 pages sans date de modification, 926 images de
partage sans description, 165 pages sans Open Graph du tout. Réparer chaque générateur, c'est
vingt-cinq occasions de récidiver ; cette passe-ci tient l'invariant pour toutes les pages,
présentes et futures.

Ce qu'elle fait, uniquement à partir de ce que la page contient déjà — rien n'est inventé :

- titre ramené entre 15 et 65 caractères : on garde les segments de gauche et on s'arrête
  avant de dépasser (« Port de X (France) — fiche de port » plutôt que 87 caractères) ;
- description tenue entre 60 et 165 caractères, coupée à la fin d'une phrase ou d'un mot ;
- `og:title`, `og:description`, `og:url`, `og:image`, `og:image:alt`, `twitter:card` et
  `twitter:image` posés s'ils manquent, image absolue si elle était relative ;
- `dateModified` dans le JSON-LD. Page jamais vue : la date que le générateur a déjà écrite,
  sinon celle du fichier. Ensuite : la date du dernier vrai changement de la page, gardée
  dans `site/dates-modif.json` (publiée avec le site ; à défaut, la page
  déjà publiée sert de mémoire) : sans ce garde-fou, chaque reconstruction daterait les
  3 000 pages du jour et Google apprendrait à ignorer la date.

Idempotente : passée deux fois de suite, la seconde ne change rien.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
from datetime import date
from html import escape, unescape
from pathlib import Path
from urllib.parse import urljoin

SITE_URL = "https://sailingmore.fr"
NOM = "Sailing More"
IMAGE_DEFAUT = f"{SITE_URL}/og-image.jpg"
LOCALES = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES",
           "pt": "pt_PT", "pl": "pl_PL"}
MEMOIRE = "dates-modif.json"  # publiée avec le site : une reconstruction ailleurs la retrouve
SITE = Path(__file__).resolve().parent.parent / "projets" / "sailingmore" / "site"
JOUR = date.today().isoformat()

_ESPACE = re.compile(r"\s+")
# Le « : » compte aussi : sans lui « Porto turistico — 43.91°N 8.09°E (Italie) : … » perdait ses
# coordonnées, et des dizaines de fiches finissaient avec le même titre.
_SEP = re.compile(r"(\s+[|·—:]\s+)")
_BALISES = re.compile(r"<[^>]+>")
# Mots qu'une coupe ne doit pas laisser en fin de titre (six langues du site, plus le polonais).
_MOT_PENDANT = re.compile(
    r"\s+(?:de|du|des|la|le|les|et|à|au|aux|en|un|une|of|the|and|a|an|to|in|der|die|das|und|von|"
    r"di|del|della|e|il|el|y|los|las|da|do|dos|o|i|w|z|&|-|–|:|/)$", re.I)


# --------------------------------------------------------------------------- texte

def _attr(v: str) -> str:
    """Valeur d'attribut : ce que le lecteur compte doit être ce que le HTML pèse."""
    return (v.replace("&", "&amp;").replace('"', "&quot;")
             .replace("<", "&lt;").replace(">", "&gt;"))


def _propre(t: str) -> str:
    return _ESPACE.sub(" ", (t or "")).strip()


def _sans_queue(t: str, mini: int) -> str:
    """Retire d'une coupe la parenthèse restée ouverte et les mots de liaison pendants."""
    if t.count("(") > t.count(")") and t.rfind("(") > mini:
        t = t[:t.rfind("(")]
    t = t.strip(" |·—,;:")
    while True:
        neuf = _MOT_PENDANT.sub("", t).strip(" |·—,;:")
        if neuf == t or len(neuf) < mini:
            return t
        t = neuf


def titre_court(titre: str, maxi: int = 65, mini: int = 15) -> str:
    """Ramène un titre (texte, sans entités) dans les bornes, jamais au milieu d'un mot ni à vide."""
    t = _propre(titre)
    if len(t) < mini:
        t = f"{t} | {NOM}".strip(" |") if t else NOM
    if len(t) <= maxi:
        return t
    morceaux = _SEP.split(t)
    garde = morceaux[0]
    for i in range(1, len(morceaux) - 1, 2):
        candidat = garde + morceaux[i] + morceaux[i + 1]
        if len(candidat) > maxi:
            # Rien d'autre que le nom : on essaie le segment suivant jusqu'à sa première virgule
            # (« École X — stages de voile » plutôt que « École X » tout court).
            debut = garde + morceaux[i] + morceaux[i + 1].split(",")[0]
            if i == 1 and "," in morceaux[i + 1] and len(debut) <= maxi:
                garde = debut
            break
        garde = candidat
    # Premier segment trop long, ou trop court pour tenir seul : coupe au dernier mot avant la borne.
    if len(garde) > maxi or len(garde) < mini:
        coupe = t[:maxi + 1]
        espace = coupe.rfind(" ")
        garde = _sans_queue(coupe[:espace] if espace >= mini else t[:maxi], mini)
    return garde.strip(" |·—,")


def _titre_balise(titre: str, maxi: int = 65) -> str:
    """Comme `titre_court`, mais la borne vaut pour le titre tel qu'écrit (`&amp;` pèse 5)."""
    borne = maxi
    court = titre_court(titre, borne)
    while len(escape(court, quote=False)) > maxi and borne > 20:
        borne -= 1
        court = titre_court(titre, borne)
    return court


def description_juste(texte: str, maxi: int = 165) -> str:
    """Coupe une description trop longue à la fin d'une phrase, sinon au dernier mot avant la borne."""
    d = _propre(texte)
    if len(d) <= maxi:
        return d
    bout = d[:maxi]
    for ponctuation in (". ", "! ", "? "):
        ou = bout.rfind(ponctuation)
        if ou >= 60:
            return bout[:ou + 1].strip()
    bout = d[:maxi - 1]  # la place des points de suspension
    espace = bout.rfind(" ")
    return (bout[:espace] if espace >= 60 else bout).strip(" ,;:") + "…"


def _borne(v: str, maxi: int = 165) -> str:
    """Ramène une valeur sous la borne en longueur écrite, pas en longueur perçue."""
    v = _propre(v)
    if len(_attr(v)) <= maxi:
        return v
    while len(_attr(v)) > maxi - 1 and len(v) > 60:
        espace = v.rfind(" ", 0, len(v) - 1)
        v = v[:espace] if espace > 60 else v[:-1]
    return v.rstrip(" ,;:-") + "…"


def _complete(desc: str, html: str, mini: int = 60, maxi: int = 165) -> str:
    """Complète une description trop courte avec les phrases de la page elle-même — rien d'inventé."""
    if len(_attr(desc)) >= mini:
        return desc
    corps = re.sub(r"<(script|style|nav|header|footer)\b.*?</\1>", " ", html, flags=re.S | re.I)
    m = re.search(r"<main\b[^>]*>(.*?)</main>", corps, re.S | re.I)
    paragraphes = re.findall(r"<p\b[^>]*>(.*?)</p>", m.group(1) if m else corps, re.S | re.I)
    phrases = [p.strip() for bloc in paragraphes
               for p in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Þ«])", _propre(unescape(_BALISES.sub(" ", bloc))))
               if len(p.strip()) > 12 and p.strip().endswith((".", "!", "?"))]
    for phrase in phrases:
        nue, deja = phrase.rstrip(".!? ").lower(), desc.rstrip(".!? ").lower()
        if nue in deja or deja in nue:
            continue
        fin = "" if desc.rstrip().endswith((".", "!", "?", "…")) else "."
        candidat = f"{desc.rstrip()}{fin} {phrase}"
        if len(_attr(candidat)) > maxi:
            break
        desc = candidat
        if len(_attr(desc)) >= mini:
            break
    return desc


def _texte_visible(html: str, maxi: int = 165) -> str:
    """Le début du texte de la page, balises retirées : servi seulement si aucune description n'existe."""
    corps = re.sub(r"<(script|style|nav|header|footer)\b.*?</\1>", " ", html, flags=re.S | re.I)
    m = re.search(r"<main\b[^>]*>(.*?)</main>", corps, re.S | re.I)
    bloc = m.group(1) if m else corps
    texte = _propre(_BALISES.sub(" ", bloc))
    return description_juste(texte, maxi)


# --------------------------------------------------------------------------- balises

def _meta(html: str, nom: str) -> str | None:
    m = re.search(r'<meta\s+(?:property|name)="%s"\s+content="([^"]*)"' % re.escape(nom), html, re.I)
    if not m:
        m = re.search(r'<meta\s+content="([^"]*)"\s+(?:property|name)="%s"' % re.escape(nom), html, re.I)
    return m.group(1) if m else None


def _remplace_meta(html: str, nom: str, valeur: str) -> str:
    v = _attr(unescape(valeur))
    motif = re.compile(r'(<meta\s+(?:property|name)="%s"\s+content=")[^"]*(")' % re.escape(nom), re.I)
    if motif.search(html):
        return motif.sub(lambda m: m.group(1) + v + m.group(2), html, count=1)
    motif2 = re.compile(r'(<meta\s+content=")[^"]*("\s+(?:property|name)="%s")' % re.escape(nom), re.I)
    if motif2.search(html):
        return motif2.sub(lambda m: m.group(1) + v + m.group(2), html, count=1)
    return html


def _pose(html: str, balises: list[str]) -> str:
    if not balises:
        return html
    bloc = "".join(balises)
    m = re.search(r"</head>", html, re.I)
    if not m:
        return html
    return html[:m.start()] + bloc + html[m.start():]


def _canonique(html: str, page: str) -> str:
    m = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', html, re.I)
    if m:
        return unescape(m.group(1))
    if page == "index.html" or page.endswith("/index.html"):
        page = page[:-len("index.html")]
    return f"{SITE_URL}/{page}"


def _premiere_image(html: str, page: str = "") -> str | None:
    for m in re.finditer(r'<img\s[^>]*src="([^"]+)"', html, re.I):
        src = unescape(m.group(1).strip())
        if not src or src.startswith("data:") or src.split("?")[0].lower().endswith(".svg"):
            continue
        return urljoin(f"{SITE_URL}/{page}", src)
    return None


# --------------------------------------------------------------------------- JSON-LD

FOND = ("lexique.html", "regles-de-course.html", "bateaux.html", "chants-de-marin.html", "equivalences.html")
_AUTEUR = {"@type": "Organization", "name": NOM, "url": f"{SITE_URL}/"}


def _auteur(html: str, page: str) -> str:
    """Tâche 76 : une page de fond dit qui l'écrit (`author`, `publisher`) à côté de `dateModified`.
    Posé sur la WebPage/Article/CollectionPage de la page, jamais écrasé s'il existe déjà."""
    if page not in FOND:
        return html
    for m in list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)):
        brut = m.group(1)
        try:
            donnees = json.loads(brut)
        except (ValueError, TypeError):
            continue
        noeuds = donnees.get("@graph") if isinstance(donnees, dict) else None
        if not isinstance(noeuds, list):
            noeuds = [donnees] if isinstance(donnees, dict) else []
        change = False
        for n in noeuds:
            if isinstance(n, dict) and n.get("@type") in ("WebPage", "CollectionPage", "Article"):
                for cle in ("author", "publisher"):
                    if cle not in n:
                        n[cle] = dict(_AUTEUR)
                        change = True
        if change:
            neuf = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            return html.replace(brut, neuf, 1)
    return html


def _jsonld_insert(html: str, date_maj: str, canonique: str, titre: str, langue: str) -> str:
    """Pose `dateModified` dans les données structurées, ou crée un nœud WebPage s'il n'y en a pas."""
    blocs = list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S))
    change = False
    deja = False
    for m in blocs:
        brut = m.group(1)
        try:
            donnees = json.loads(brut)
        except (ValueError, TypeError):
            continue
        if "dateModified" in brut:
            deja = True
            neuf = re.sub(r'("dateModified"\s*:\s*)"[^"]*"', lambda x: f'{x.group(1)}"{date_maj}"', brut)
            if neuf != brut:
                html = html.replace(brut, neuf, 1)
            continue
        if deja or change or not isinstance(donnees, dict):
            continue
        noeuds = donnees.get("@graph")
        if isinstance(noeuds, list) and noeuds:
            for noeud in noeuds:
                if isinstance(noeud, dict) and noeud.get("@type") in (
                        "WebPage", "CollectionPage", "Article", "ItemPage", "ProfilePage"):
                    noeud["dateModified"] = date_maj
                    break
            else:
                noeuds.append({"@type": "WebPage", "@id": canonique + "#page",
                               "url": canonique, "name": titre, "inLanguage": langue,
                               "dateModified": date_maj, "isPartOf": {"@id": f"{SITE_URL}/#site"}})
        elif donnees.get("@type") in ("WebPage", "CollectionPage", "Article", "ItemPage", "ProfilePage",
                                      "AboutPage", "FAQPage", "WebSite"):
            donnees["dateModified"] = date_maj
        else:
            # Fil d'Ariane, lieu, produit… : `dateModified` n'y a pas de sens, on pose une WebPage à côté.
            continue
        neuf = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        html = html.replace(brut, neuf, 1)
        change = True
    if change or deja:
        return html
    # Aucun bloc utilisable : on en pose un, minimal et vrai.
    noeud = {"@context": "https://schema.org", "@type": "WebPage", "@id": canonique + "#page",
             "url": canonique, "name": titre, "inLanguage": langue, "dateModified": date_maj,
             "isPartOf": {"@id": f"{SITE_URL}/#site"}}
    bloc = json.dumps(noeud, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return _pose(html, [f'<script type="application/ld+json">{bloc}</script>'])


# Page profonde -> sa page mère (menu du 26/11/2026). Premier préfixe qui convient.
_MERES = (("ports/", "ports.html", "Ports du monde"), ("ports-", "ports.html", "Ports du monde"),
          ("lexique/", "lexique.html", "Lexique"), ("lexique-", "lexique.html", "Lexique"),
          ("stages-", "stages.html", "Stages de voile"), ("comparatif-stages", "stages.html", "Stages de voile"),
          ("comparatif-team", "stages.html", "Stages de voile"), ("cours-", "cours.html", "Cours théoriques"),
          ("permis-", "cours.html", "Cours théoriques"), ("references", "cours.html", "Cours théoriques"),
          ("simulateur", "cours.html", "Cours théoriques"), ("comparatif-bateaux", "bateaux.html", "Bateaux"),
          ("questionnaire-bateau", "bateaux.html", "Bateaux"), ("boat-diagram", "bateaux.html", "Bateaux"))


def _fil_ariane(html: str, page: str, titre: str, langue: str) -> str:
    """Pose un BreadcrumbList sur toute page profonde qui n'en a pas. L'accueil n'en a pas besoin.
    La page mère n'est nommée qu'en français ; les autres langues ont « accueil > page »."""
    import jsonld
    nom_fichier = page.rsplit("/", 1)[-1]
    if ("BreadcrumbList" in html or langue not in jsonld.ACCUEIL or nom_fichier.startswith("_")
            or nom_fichier == "404.html" or re.fullmatch(r"(?:(?:de|en|es|it|pt)/)?index[.]html", page)):
        return html
    paires = [(jsonld.ACCUEIL[langue], f"{SITE_URL}/")]
    if langue == "fr":
        for prefixe, mere, nom in _MERES:
            if page.startswith(prefixe) and page != mere:
                paires.append((nom, f"{SITE_URL}/{mere}"))
                break
    dernier = re.split(r" +[|—] +", titre)[0].strip()
    paires.append((dernier or titre, f"{SITE_URL}/{page}"))
    return _pose(html, [jsonld.bloc(jsonld.fil_de(*paires))])


# --------------------------------------------------------------------------- une page

def reparer(html: str, page: str, date_maj: str) -> tuple[str, list[str]]:
    """Rend le HTML corrigé et la liste des corrections posées. `page` est relatif à la racine du site."""
    if "</head>" not in html or "<html" not in html.lower():
        return html, []
    corrige = []
    langue = re.search(r'<html[^>]*\blang="([^"]+)"', html, re.I)
    langue = langue.group(1) if langue else "fr"

    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    brut = m.group(1).strip() if m else ""
    titre = _propre(unescape(brut))
    titre_neuf = _titre_balise(titre) if titre else ""
    # On ne réécrit la balise que si elle est hors bornes : un titre juste reste à l'octet près.
    if titre and not 15 <= len(brut) <= 65:
        ecrit = escape(titre_neuf, quote=False)
        if ecrit != brut:
            html = html[:m.start(1)] + ecrit + html[m.end(1):]
            corrige.append("titre ajusté")
    elif titre:
        titre_neuf = titre

    desc = _meta(html, "description")
    desc = unescape(desc) if desc else desc
    if not desc:
        desc = unescape(_meta(html, "og:description") or _texte_visible(html))
        desc = _borne(desc) if desc else desc
        if desc:
            if _meta(html, "description") is None:
                html = _pose(html, [f'<meta name="description" content="{_attr(desc)}">'])
            else:
                html = _remplace_meta(html, "description", desc)
            corrige.append("description posée")
    elif not 60 <= len(_meta(html, "description")) <= 165:
        desc_neuve = _borne(_complete(description_juste(desc), html))
        if _attr(desc_neuve) != _meta(html, "description"):
            html = _remplace_meta(html, "description", desc_neuve)
            desc = desc_neuve
            corrige.append("description ajustée")
    desc = desc or ""

    canonique = _canonique(html, page)
    image = _meta(html, "og:image")
    image = unescape(image) if image else image
    if image and not image.startswith(("http://", "https://")):
        image = urljoin(f"{SITE_URL}/{page}", image)
        html = _remplace_meta(html, "og:image", image)
        corrige.append("image de partage absolue")
    image_absente = not image
    if image_absente:
        image = _premiere_image(html, page) or IMAGE_DEFAUT
        corrige.append("image de partage posée")

    voulues = [
        ("property", "og:title", titre_neuf or NOM),
        ("property", "og:description", description_juste(desc)),
        ("property", "og:url", canonique),
        ("property", "og:type", "website"),
        ("property", "og:site_name", NOM),
        ("property", "og:locale", LOCALES.get(langue, langue.replace("-", "_"))),
        ("property", "og:image", image),
        ("property", "og:image:alt", titre_court(titre_neuf or NOM, maxi=110)),
        ("name", "twitter:card", "summary_large_image"),
        ("name", "twitter:image", image),
    ]
    balises = []
    for cle, nom, valeur in voulues:
        actuelle = _meta(html, nom)
        if actuelle or not valeur:
            continue
        if nom == "og:image:alt":
            corrige.append("image de partage décrite")
        if actuelle == "":  # balise présente mais vide : on la remplit, sans doublon
            html = _remplace_meta(html, nom, valeur)
            continue
        balises.append(f'<meta {cle}="{nom}" content="{_attr(valeur)}">')
        if nom == "og:image" and image_absente and image == IMAGE_DEFAUT:
            balises.append('<meta property="og:image:width" content="1200">')
            balises.append('<meta property="og:image:height" content="630">')
    html = _pose(html, balises)

    if "dateModified" not in html:
        corrige.append("date de modification")
    html = _jsonld_insert(html, date_maj, canonique, titre_neuf or NOM, langue)
    avant = html
    html = _fil_ariane(html, page, titre_neuf or NOM, langue)
    if html != avant:
        corrige.append("fil d'Ariane")
    avant = html
    html = _auteur(html, page)
    if html != avant:
        corrige.append("auteur des données structurées")
    return html, corrige


# --------------------------------------------------------------------------- le site

def _empreinte(html: str) -> str:
    """Empreinte de ce que lit le visiteur : titre, description, texte et légendes d'images.

    Ni CSS, ni scripts, ni menu, ni pied, ni données structurées : un changement d'habillage ne
    doit pas redater 3 000 pages, et la date ne peut pas se dater elle-même."""
    titre = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    corps = re.search(r"<body\b.*", html, re.S | re.I)
    corps = corps.group(0) if corps else html
    corps = re.sub(r"<!--.*?-->", " ", corps, flags=re.S)
    corps = re.sub(r"<(script|style|nav|header|footer)\b.*?</\1>", " ", corps, flags=re.S | re.I)
    legendes = re.findall(r'<img\s[^>]*\balt="([^"]*)"', corps, re.I)
    contenu = [titre.group(1) if titre else "", _meta(html, "description") or "",
               _BALISES.sub(" ", corps), *legendes]
    return hashlib.sha256(_propre(" ".join(contenu)).encode("utf-8")).hexdigest()[:16]


def _date_ecrite(html: str) -> str | None:
    ecrites = re.findall(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2}[^"]*)"', html)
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
    bilan = {"vues": 0, "touchees": 0, "corrections": {}, "dates_bougees": 0, "restes": []}
    fichiers = sorted(glob.glob(str(Path(racine) / "**" / "*.html"), recursive=True))
    for chemin in fichiers:
        rel = os.path.relpath(chemin, racine).replace(os.sep, "/")
        if filtre and not rel.startswith(filtre):
            continue
        try:
            html = Path(chemin).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if "noindex" in (_meta(html, "robots") or "").lower():
            continue
        if not re.search(r"<html", html, re.I) or re.search(r'http-equiv="refresh"', html, re.I):
            continue
        bilan["vues"] += 1
        memoire = dates.get(rel) or _depuis_publie(rel, precedent)
        neuf, corrections, entree = dater(html, rel, memoire, chemin)
        if memoire and entree["date"] != memoire.get("date"):
            bilan["dates_bougees"] += 1
        dates[rel] = entree
        if neuf != html:
            bilan["touchees"] += 1
            for c in corrections:
                bilan["corrections"][c] = bilan["corrections"].get(c, 0) + 1
            if verbeux:
                print(f"  {rel} : {', '.join(corrections) or 'date'}")
            if ecrire:
                Path(chemin).write_text(neuf, encoding="utf-8")
        if limite and bilan["vues"] >= limite:
            break
    if ecrire:
        (Path(racine) / MEMOIRE).write_text(
            json.dumps(dates, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    return bilan


def main(argv: list[str]) -> int:
    ecrire = "--ecrire" in argv
    verbeux = "--verbeux" in argv
    filtre = ""
    limite = 0
    if "--filtre" in argv:
        filtre = argv[argv.index("--filtre") + 1]
    if "--limite" in argv:
        limite = int(argv[argv.index("--limite") + 1])
    bilan = passer(ecrire=ecrire, filtre=filtre, limite=limite, verbeux=verbeux)
    print(f"pages vues : {bilan['vues']}, touchées : {bilan['touchees']}, "
          f"dates mises à jour : {bilan['dates_bougees']}")
    for c, n in sorted(bilan["corrections"].items(), key=lambda x: -x[1]):
        print(f"  {c} : {n}")
    if not ecrire:
        print("(essai : rien n'a été écrit ; ajouter --ecrire)")
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))
