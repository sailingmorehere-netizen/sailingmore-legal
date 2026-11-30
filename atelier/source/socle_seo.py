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
- `dateModified` dans le JSON-LD, avec la date du dernier vrai changement de la page, gardée
  dans `site/.dates-modif.json` : sans ce garde-fou, chaque reconstruction daterait les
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
from pathlib import Path

SITE_URL = "https://sailingmore.fr"
NOM = "Sailing More"
IMAGE_DEFAUT = f"{SITE_URL}/og-image.jpg"
SITE = Path("/opt/data/projets/sailingmore/site")
JOUR = date.today().isoformat()

_ESPACE = re.compile(r"\s+")
_SEP = re.compile(r"(\s+[|·—]\s+)")
_BALISES = re.compile(r"<[^>]+>")


# --------------------------------------------------------------------------- texte

def _attr(v: str) -> str:
    """Valeur d'attribut : ce que le lecteur compte doit être ce que le HTML pèse."""
    return (v.replace("&", "&amp;").replace('"', "&quot;")
             .replace("<", "&lt;").replace(">", "&gt;"))


def _propre(t: str) -> str:
    return _ESPACE.sub(" ", (t or "")).strip()


def titre_court(titre: str, maxi: int = 65, mini: int = 15) -> str:
    """Ramène un titre dans les bornes en gardant les segments de gauche, jamais au milieu d'un mot."""
    t = _propre(titre)
    if len(t) < mini:
        t = f"{t} | {NOM}".strip(" |") if t else NOM
    if len(t) <= maxi:
        return t
    morceaux = _SEP.split(t)
    garde = morceaux[0]
    i = 1
    while i + 1 < len(morceaux) + 1 and i + 1 <= len(morceaux):
        candidat = garde + morceaux[i] + (morceaux[i + 1] if i + 1 < len(morceaux) else "")
        if len(candidat) > maxi:
            break
        garde = candidat
        i += 2
    if len(garde) > maxi:  # un seul segment trop long : coupe au dernier espace avant la borne
        coupe = garde[:maxi]
        espace = coupe.rfind(" ")
        garde = coupe[:espace] if espace > mini else coupe
    return garde.strip(" |·—,")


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
    texte = _texte_visible(html, 4000)
    phrases = [p.strip() for p in re.split(r"(?<=[.!?])\s+", texte) if len(p.strip()) > 12]
    for phrase in phrases:
        if phrase[:40] in desc:
            continue
        candidat = f"{desc.rstrip()} {phrase}"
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
    from html import unescape as u
    v = _attr(u(valeur))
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
        return m.group(1)
    return f"{SITE_URL}/{page}"


def _premiere_image(html: str, page: str = "") -> str | None:
    for m in re.finditer(r'<img\s[^>]*src="([^"]+)"', html, re.I):
        src = m.group(1).strip()
        if not src or src.startswith("data:"):
            continue
        if src.startswith(("http://", "https://")):
            return src
        if src.startswith("/"):
            return SITE_URL + src
        dossier = os.path.dirname(page)
        return f"{SITE_URL}/{dossier}/{src}" if dossier else f"{SITE_URL}/{src}"
    return None


def page_dir(src: str) -> str:
    return os.path.dirname(src).strip("/") + "/" if os.path.dirname(src) else ""


# --------------------------------------------------------------------------- JSON-LD

def _jsonld_insert(html: str, date_maj: str, canonique: str, titre: str, langue: str) -> str:
    """Pose `dateModified` dans les données structurées, ou crée un nœud WebPage s'il n'y en a pas."""
    blocs = list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S))
    if blocs:
        change = False
        deja = False
        for m in blocs:
            brut = m.group(1)
            try:
                donnees = json.loads(brut)
            except (ValueError, TypeError):
                continue
            if json.dumps(donnees).find("dateModified") >= 0:
                deja = True
                neuf = re.sub(r'"dateModified"\s*:\s*"[^"]*"', f'"dateModified":"{date_maj}"', brut)
                if neuf != brut:
                    html = html.replace(brut, neuf, 1)
                    change = True
                continue
            noeuds = donnees.get("@graph") if isinstance(donnees, dict) else None
            if isinstance(noeuds, list) and noeuds:
                for noeud in noeuds:
                    if not isinstance(noeud, dict):
                        continue
                    t = noeud.get("@type")
                    if t in ("WebPage", "CollectionPage", "Article", "ItemPage", "ProfilePage"):
                        noeud["dateModified"] = date_maj
                        change = True
                        break
                else:
                    noeuds.append({"@type": "WebPage", "@id": canonique + "#page",
                                   "url": canonique, "name": titre, "inLanguage": langue,
                                   "dateModified": date_maj, "isPartOf": {"@id": f"{SITE_URL}/#site"}})
                    change = True
            elif isinstance(donnees, dict):
                donnees["dateModified"] = date_maj
                change = True
            if change:
                neuf = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
                html = html.replace(brut, neuf, 1)
        if change or deja:
            return html
    # Aucun bloc utilisable : on en pose un, minimal et vrai.
    noeud = {"@context": "https://schema.org", "@type": "WebPage", "@id": canonique + "#page",
             "url": canonique, "name": titre, "inLanguage": langue, "dateModified": date_maj,
             "isPartOf": {"@id": f"{SITE_URL}/#site"}}
    bloc = json.dumps(noeud, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return _pose(html, [f'<script type="application/ld+json">{bloc}</script>'])


# --------------------------------------------------------------------------- une page

def reparer(html: str, page: str, date_maj: str) -> tuple[str, list[str]]:
    """Rend le HTML corrigé et la liste des corrections posées. `page` est relatif à la racine du site."""
    from html import escape as e, unescape as u
    if "</head>" not in html or "<html" not in html.lower():
        return html, []
    corrige = []
    langue = re.search(r'<html[^>]*\blang="([^"]+)"', html, re.I)
    langue = langue.group(1) if langue else "fr"

    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    titre = _propre(m.group(1)) if m else ""
    titre_neuf = titre_court(titre) if titre else ""
    if titre and titre_neuf != titre:
        html = html[:m.start(1)] + e(titre_neuf, quote=False) + html[m.end(1):]
        corrige.append("titre raccourci")

    desc = _meta(html, "description")
    desc = u(desc) if desc else desc
    if not desc:
        desc = _meta(html, "og:description") or _texte_visible(html)
        if desc:
            html = _pose(html, [f'<meta name="description" content="{_attr(desc)}">'])
            corrige.append("description posée")
    else:
        ancienne = desc
        desc_neuve = _borne(_complete(description_juste(desc), html))
        brut = _meta(html, "description") or ""
        if desc_neuve != ancienne or brut != _attr(desc_neuve):
            html = _remplace_meta(html, "description", desc_neuve)
            desc = desc_neuve
            corrige.append("description ajustée" if desc_neuve != ancienne else "description normalisée")
    desc = desc or ""

    canonique = _canonique(html, page)
    image = _meta(html, "og:image")
    if image and not image.startswith(("http://", "https://")):
        absolute = SITE_URL + (image if image.startswith("/") else "/" + image)
        html = _remplace_meta(html, "og:image", absolute)
        image = absolute
        corrige.append("image de partage absolue")

    balises = []
    if not _meta(html, "og:title"):
        balises.append(f'<meta property="og:title" content="{_attr(titre_neuf or NOM)}">')
    if not _meta(html, "og:description") and desc:
        balises.append(f'<meta property="og:description" content="{_attr(description_juste(desc))}">')
    if not _meta(html, "og:url"):
        balises.append(f'<meta property="og:url" content="{_attr(canonique)}">')
    if not _meta(html, "og:type"):
        balises.append('<meta property="og:type" content="website">')
    if not _meta(html, "og:site_name"):
        balises.append(f'<meta property="og:site_name" content="{NOM}">')
    if not _meta(html, "og:locale"):
        balises.append(f'<meta property="og:locale" content="{langue.replace("-", "_")}">')
    if not image:
        image = _premiere_image(html, page) or IMAGE_DEFAUT
        balises.append(f'<meta property="og:image" content="{_attr(image)}">')
        if image == IMAGE_DEFAUT:
            balises.append('<meta property="og:image:width" content="1200">')
            balises.append('<meta property="og:image:height" content="630">')
        corrige.append("image de partage posée")
    if not _meta(html, "og:image:alt"):
        alt = titre_court(titre_neuf or NOM, maxi=110)
        balises.append(f'<meta property="og:image:alt" content="{_attr(alt)}">')
        corrige.append("image de partage décrite")
    if not _meta(html, "twitter:card"):
        balises.append('<meta name="twitter:card" content="summary_large_image">')
    if not _meta(html, "twitter:image") and image:
        balises.append(f'<meta name="twitter:image" content="{_attr(image)}">')
    html = _pose(html, balises)

    if "dateModified" not in html:
        corrige.append("date de modification")
    html = _jsonld_insert(html, date_maj, canonique, titre_neuf or NOM, langue)
    return html, corrige


# --------------------------------------------------------------------------- le site

def _empreinte(html: str) -> str:
    """Empreinte du contenu, la date de modification neutralisée : elle ne doit pas se dater elle-même."""
    masque = re.sub(r'"dateModified"\s*:\s*"[^"]*"', '"dateModified":"X"', html)
    return hashlib.sha256(masque.encode("utf-8")).hexdigest()[:16]


def _lire_dates(site: Path) -> dict:
    try:
        return json.loads((Path(site) / ".dates-modif.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def passer(racine: Path = SITE, ecrire: bool = True, filtre: str = "", limite: int = 0,
           verbeux: bool = False) -> dict:
    """Passe toutes les pages du site. Rend un compte-rendu ; n'écrit que si `ecrire`."""
    dates = _lire_dates(racine)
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
        if not re.search(r"<html", html, re.I):
            continue
        bilan["vues"] += 1
        ancienne = dates.get(rel, {}).get("date")
        neuf, corrections = reparer(html, rel, ancienne or JOUR)
        empreinte = _empreinte(neuf)
        if empreinte != dates.get(rel, {}).get("empreinte"):
            date_maj = JOUR
            bilan["dates_bougees"] += 1
        else:
            date_maj = ancienne or JOUR
        if date_maj != ancienne:
            neuf, _ = reparer(neuf, rel, date_maj)
            neuf = _jsonld_insert(neuf, date_maj, _canonique(neuf, rel), NOM, "fr")
            empreinte = _empreinte(neuf)
        dates[rel] = {"empreinte": empreinte, "date": date_maj}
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
        (Path(racine) / ".dates-modif.json").write_text(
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
