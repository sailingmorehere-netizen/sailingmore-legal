#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Les trois pages d'index sous 400 000 octets : ports, stages, lexique (tâche 89, 03/12/2026).

Passe posée APRÈS la dernière écriture de page (accueil_site), avant le sitemap :

- les gros blocs `<script>` en ligne (données, application) partent dans un `.js` à la racine du site ;
- la liste en HTML réel est coupée à 200 entrées : `x.html` garde les premières, `x-2.html`, `x-3.html`…
  portent la suite (`x-1.html` répond 301 vers `x.html`, voir `.htaccess`) ;
- le JSON-LD de chaque page ne décrit que ses propres entrées ;
- les copies `/de/ /en/ /es/ /it/ /pt/` reçoivent le même traitement et renvoient vers les mêmes suites.

Idempotent. Pour qui lit les données dans la page : `entier(chemin)` rend les blocs remis en ligne.
Revenir en arrière : retirer l'appel `decoupe_index` d'accueil_site et reconstruire (ports.html :
`python3 scripts/decoupe_index.py --recoller`).

    python3 scripts/decoupe_index.py [dossier]
"""
from __future__ import annotations

import hashlib
import html as H
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402

URL = tete_page.URL
FAMILLES = ("ports", "stages", "lexique")
PAR_PAGE = 200
PLAFOND = 400_000
GROS = 20_000                      # un bloc <script> plus lourd sort de la page
MARQUE = "<!--decoupe-index-->"
MOT_PAGES = {"fr": "Pages", "en": "Pages", "de": "Seiten", "it": "Pagine", "es": "Páginas", "pt": "Páginas"}
SUITE = re.compile(r"^(ports|stages|lexique)-([2-9]|[1-9]\d+)\.html$")

_SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S)
_SORTI = re.compile(r'<script( defer)? src="/([\w-]+\.js)\?v=\w+" data-decoupe="(js|json:[\w-]+)"></script>')
_LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


# ------------------------------------------------------------------ sortir les gros scripts

def _sortir(page: str, site: Path, prefixe: str, differer: bool) -> str:
    rang: dict[str, int] = {}

    def un(m):
        attrs, corps = m[1], m[2]
        if len(corps) < GROS or "src=" in attrs or "ld+json" in attrs:
            return m[0]
        ident = re.search(r'\bid="([\w-]+)"', attrs)
        if "application/json" in attrs:
            if not ident:
                return m[0]
            genre, nom = f"json:{ident[1]}", f"{prefixe}-donnees"
            js = ("(function(){var s=document.createElement('script');s.type='application/json';"
                  f"s.id='{ident[1]}';s.textContent=" + json.dumps(corps, ensure_ascii=False)
                  + ";var c=document.currentScript;c.parentNode.insertBefore(s,c)})();\n")
            defer = ""
        elif not attrs.strip():
            genre, nom, js = "js", f"{prefixe}-app", corps
            defer = " defer" if differer else ""
        else:
            return m[0]
        rang[nom] = rang.get(nom, 0) + 1
        if rang[nom] > 1:
            nom = f"{nom}-{rang[nom]}"
        (site / f"{nom}.js").write_text(js, encoding="utf-8")
        v = hashlib.sha256(js.encode("utf-8")).hexdigest()[:8]
        return f'<script{defer} src="/{nom}.js?v={v}" data-decoupe="{genre}"></script>'

    return _SCRIPT.sub(un, page)


def entier(chemin: Path) -> str:
    """La page avec ses scripts remis en ligne (pour les outils qui lisent les données dedans)."""
    chemin = Path(chemin)
    page = chemin.read_text(encoding="utf-8")
    site = chemin.parent.parent if chemin.parent.name in tete_page.AUTRES else chemin.parent

    def un(m):
        js = (site / m[2]).read_text(encoding="utf-8")
        if m[3] == "js":
            return f"<script>{js}</script>"
        corps, _ = json.JSONDecoder().raw_decode(js, js.index("s.textContent=") + len("s.textContent="))
        return f'<script id="{m[3][5:]}" type="application/json">{corps}</script>'

    return _SORTI.sub(un, page)


# ------------------------------------------------------------------ les listes

def _paquets(liste: list, n: int = PAR_PAGE) -> list[list]:
    return [liste[i:i + n] for i in range(0, len(liste), n)]


def _nav(famille: str, courante: int, total: int, langue: str = "fr") -> str:
    liens = []
    for i in range(1, total + 1):
        if i == 1:
            href = f"/{famille}.html" if langue == "fr" else f"/{langue}/{famille}.html"
        else:
            href = f"/{famille}-{i}.html"
        ici = ' aria-current="page"' if i == courante else ""
        liens.append(f'<a href="{href}"{ici} style="display:inline-block;min-width:44px;padding:.6rem .4rem;'
                     f'text-align:center;{"font-weight:800" if ici else ""}">{i}</a>')
    mot = MOT_PAGES.get(langue, "Pages")
    return f'<nav class="suite-pages" aria-label="{mot}"><span>{mot}</span> {"".join(liens)}</nav>'


def _ld(page: str, filtre) -> str:
    """Applique `filtre(graphe) -> graphe` au JSON-LD qui porte la liste."""
    def un(m):
        try:
            j = json.loads(m[2])
        except ValueError:
            return m[0]
        g = j.get("@graph")
        if not g or not any(x.get("@type") in ("ItemList", "DefinedTermSet") for x in g):
            return m[0]
        j["@graph"] = filtre(g)
        return m[1] + json.dumps(j, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + m[3]
    return _LD.sub(un, page)


def _suite(famille: str, n: int, total: int, titre: str, intro: str, corps: str, graphe: list) -> str:
    """Une page de suite : la page D5 du socle, en français, sans hreflang (elle n'existe qu'une fois)."""
    import site_blocks  # noqa: PLC0415
    P = tete_page.peau()
    adresses = {t: f for f, t, _ in site_blocks.MENU_PAGES}
    actif = next((t for f, t, _ in site_blocks.MENU_PAGES if f == f"{famille}.html"), "")
    barre = P.entete(adresses, "", ("stages.html", "<span>Stages de voile</span>"), prefixe="/", actif=actif)
    chemin = f"{famille}-{n}.html"
    t = f"{titre}, page {n} sur {total} | Sailing More"
    ld = ""
    if graphe:
        ld = ('<script type="application/ld+json">'
              + json.dumps({"@context": "https://schema.org", "@graph": graphe}, ensure_ascii=False,
                           separators=(",", ":")).replace("</", "<\\/") + "</script>")
    css = ("main.suite{max-width:960px;margin:0 auto;padding:1.6rem 1.3rem 3rem;overflow-wrap:break-word}"
           "main.suite h2{font-size:20px;margin:2rem 0 .6rem;padding-top:.8rem;border-top:3px solid var(--encre)}"
           "main.suite h3{font-size:16px;margin:1.4rem 0 .4rem}"
           "main.suite article{border-bottom:1px solid var(--filet);padding:.4rem 0}"
           "main.suite li{padding:.35rem 0}main.suite .autres span,main.suite .vers a{margin-right:.8rem}"
           ".suite-pages{margin:1.6rem 0}")
    nav = _nav(famille, n, total)
    page = tete_page.document(
        chemin, t, f"{intro} Page {n} sur {total}.",
        f'{barre}<main class="suite"><h1>{H.escape(titre)}, page {n} sur {total}</h1>'
        f'<p>{H.escape(intro)} <a href="/{famille}.html">Revenir à la première page, avec la recherche</a>.</p>'
        f'{nav}{corps}{nav}</main>{P.pied("/")}', donnees=ld, css=css)
    # liens relatifs repris de la première page : depuis la racine, ils restent justes tels quels
    return _nettoyer(page)


def _nettoyer(page: str) -> str:
    """Une suite n'a qu'une langue : ni détecteur (qui la ferait passer pour multilingue), ni hreflang."""
    page = re.sub(r"<!--langue-debut-->.*?<!--langue-fin-->", "", page, flags=re.S)
    page = re.sub(r'<script id="sm-langue-detecteur">.*?</script>', "", page, flags=re.S)
    page = re.sub(r'<link\s+rel="alternate"\s+hreflang="[^"]*"[^>]*>', "", page)
    return page


# ---- lexique

_ZONE_LEX = re.compile(r'(<div id="liste-termes">)((?:<section class="theme".*?</section>)+)(</div>)', re.S)
_THEME = re.compile(r'<section class="theme" id="([\w-]+)"><h2>(.*?)</h2>(.*?)</section>', re.S)
_ARTICLE = re.compile(r'<article class="terme[^"]*" id="([^"]+)">.*?</article>', re.S)


def _lexique(page: str):
    zone = _ZONE_LEX.search(page)
    if not zone:
        return None
    termes = [(t[1], t[2], a[1], a[0]) for t in _THEME.finditer(zone[2]) for a in _ARTICLE.finditer(t[3])]
    lots = _paquets(termes)

    def rendu(lot):
        out, theme = "", None
        for tid, h2, _, art in lot:
            if tid != theme:
                out += ("</section>" if theme else "") + f'<section class="theme" id="{tid}"><h2>{h2}</h2>'
                theme = tid
            out += art
        return out + "</section>"

    def filtre(lot):
        cles = {x[2] for x in lot}

        def f(g):
            sortie = []
            for x in g:
                if x.get("@type") == "DefinedTerm" and str(x.get("@id", "")).split("#")[-1] not in cles:
                    continue
                if x.get("@type") == "DefinedTermSet" and "hasDefinedTerm" in x:
                    x = {**x, "hasDefinedTerm": [r for r in x["hasDefinedTerm"]
                                                 if str(r.get("@id", "")).split("#")[-1] in cles]}
                sortie.append(x)
            return sortie
        return f

    def premiere(p, langue):
        z = _ZONE_LEX.search(p)
        p = p[:z.start()] + z[1] + rendu(lots[0]) + z[3] + _nav("lexique", 1, len(lots), langue) + p[z.end():]
        return _ld(p, filtre(lots[0]))

    def suites():
        for n, lot in enumerate(lots[1:], 2):
            graphe = []
            _ld(page, lambda g, lot=lot: graphe.extend(filtre(lot)(g)) or g)
            graphe = [x for x in graphe if x.get("@type") in ("DefinedTerm", "DefinedTermSet")]
            yield n, _suite("lexique", n, len(lots), "Lexique de voile",
                            "Les mots de la voile, chacun expliqué en une phrase.", rendu(lot), graphe)

    return len(lots), premiere, suites


# ---- stages

_ZONE_ST = re.compile(r'(<details class="catalogue" id="catalogue"><summary>.*?</summary>)'
                      r'((?:<section class="cat-ecole">.*?</section>)+)(</details>)', re.S)
_ECOLE = re.compile(r'<section class="cat-ecole"><h3>(.*?)</h3><ul>(.*?)</ul></section>', re.S)
_LI = re.compile(r"<li\b.*?</li>", re.S)
_LIEN = re.compile(r'<a href="([^"]*)"[^>]*>(.*?)</a>', re.S)


def _par_groupe(lot, gabarit) -> str:
    out, groupe, li = "", None, ""
    for titre, item in lot:
        if titre != groupe:
            if groupe is not None:
                out += gabarit(groupe, li)
            groupe, li = titre, ""
        li += item
    return out + (gabarit(groupe, li) if groupe is not None else "")


def _stages(page: str):
    zone = _ZONE_ST.search(page)
    if not zone:
        return None
    offres = [(e[1], li) for e in _ECOLE.finditer(zone[2]) for li in _LI.findall(e[2])]
    lots = _paquets(offres)

    def rendu(lot):
        return _par_groupe(lot, lambda t, li: f'<section class="cat-ecole"><h3>{t}</h3><ul>{li}</ul></section>')

    # chaque entrée de l'ItemList va sur la page qui montre son offre (adresse + nom)
    elements = []
    _ld(page, lambda g: elements.extend(e for x in g if x.get("@type") == "ItemList"
                                        for e in x.get("itemListElement", [])) or g)
    places: dict = {}
    for n, lot in enumerate(lots):
        for _, li in lot:
            m = _LIEN.search(li)
            if m:
                places.setdefault((H.unescape(m[1]), H.unescape(m[2])), []).append(n)
    parts: list[list] = [[] for _ in lots]
    restes = []
    for e in elements:
        c = e.get("item", {})
        file = places.get((c.get("url"), c.get("name")))
        if file:
            parts[file.pop(0)].append(e)
        else:
            restes.append(e)
    for e in restes:
        min(parts, key=len).append(e)

    def liste(n):
        return [{**e, "position": n * PAR_PAGE + i} for i, e in enumerate(parts[n], 1)]

    def premiere(p, langue):
        z = _ZONE_ST.search(p)
        p = p[:z.start()] + z[1] + rendu(lots[0]) + _nav("stages", 1, len(lots), langue) + z[3] + p[z.end():]
        return _ld(p, lambda g: [{**x, "itemListElement": liste(0)} if x.get("@type") == "ItemList" else x
                                 for x in g])

    def suites():
        for n, lot in enumerate(lots[1:], 1):
            yield n + 1, _suite("stages", n + 1, len(lots), "Stages de voile : la liste complète",
                                f"{len(offres)} offres d'écoles de voile, école par école.", rendu(lot),
                                [{"@type": "ItemList", "numberOfItems": len(offres), "itemListElement": liste(n)}])

    return len(lots), premiere, suites


# ---- ports

_ZONE_PO = re.compile(r"(<h2>Fiches de ports</h2>)((?:<h3>.*?</h3><ul>.*?</ul>)+)(?=<h2>)", re.S)
_PAYS = re.compile(r"<h3>(.*?)</h3><ul>(.*?)</ul>", re.S)


def _ports(page: str):
    zone = _ZONE_PO.search(page)
    if not zone:
        return None
    fiches = [(p[1], li) for p in _PAYS.finditer(zone[2]) for li in _LI.findall(p[2])]
    lots = _paquets(fiches)

    def rendu(lot):
        return _par_groupe(lot, lambda t, li: f"<h3>{t}</h3><ul>{li}</ul>")

    def premiere(p, langue):
        z = _ZONE_PO.search(p)
        return p[:z.start()] + z[1] + rendu(lots[0]) + _nav("ports", 1, len(lots), langue) + p[z.end():]

    def suites():
        for n, lot in enumerate(lots[1:], 2):
            yield n, _suite("ports", n, len(lots), "Ports du monde : les fiches par pays",
                            "Les ports les plus renseignés de chaque pays (OpenStreetMap, EMODnet).",
                            rendu(lot), [])

    return len(lots), premiere, suites


DECOUPEURS = {"ports": _ports, "stages": _stages, "lexique": _lexique}


# ------------------------------------------------------------------ la passe

def pages_suite(site: Path = tete_page.SITE) -> list[str]:
    """`x-2.html`, `x-3.html`… présentes dans le site (publication et sitemap les découvrent ici)."""
    return sorted(p.name for p in Path(site).glob("*-*.html") if SUITE.match(p.name))


def passer(site: Path = tete_page.SITE) -> dict:
    site = Path(site)
    bilan: dict = {}
    for famille in FAMILLES:
        source = site / f"{famille}.html"
        if not source.is_file():
            continue
        origine = source.read_text(encoding="utf-8")
        total = 0
        if MARQUE not in origine:
            decoupe = DECOUPEURS[famille](origine)
            if decoupe:
                total, premiere, suites = decoupe
                for n, contenu in suites():
                    (site / f"{famille}-{n}.html").write_text(contenu, encoding="utf-8")
                # une suite devenue inutile renvoie à la première page, jamais de 404
                for nom in pages_suite(site):
                    m = SUITE.match(nom)
                    if m[1] == famille and int(m[2]) > total:
                        (site / nom).write_text(
                            f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
                            f'<meta http-equiv="refresh" content="0;url=/{famille}.html">\n', encoding="utf-8")
        copies = [("fr", source)] + [(l, site / l / f"{famille}.html") for l in tete_page.AUTRES]
        for langue, f in copies:
            if not f.is_file():
                continue
            page = f.read_text(encoding="utf-8")
            if MARQUE not in page:
                d = DECOUPEURS[famille](page)
                if d:          # la copie renvoie aux suites françaises : jamais au-delà de ce qui existe
                    page = d[1](page, langue).replace("</body>", MARQUE + "</body>", 1)
            prefixe = famille if langue == "fr" else f"{langue}-{famille}"
            page = _sortir(page, site, prefixe, differer=famille == "ports")
            f.write_text(page, encoding="utf-8")
            rel = f.relative_to(site).as_posix()
            bilan[rel] = len(page.encode("utf-8"))
    for nom in pages_suite(site):
        f = site / nom
        avant = f.read_text(encoding="utf-8")
        if _nettoyer(avant) != avant:
            f.write_text(_nettoyer(avant), encoding="utf-8")
        bilan[nom] = f.stat().st_size
    trop = {k: v for k, v in bilan.items() if v >= PLAFOND}
    return {"pages": bilan, "trop_lourdes": trop}


def recoller(site: Path = tete_page.SITE) -> None:
    f = Path(site) / "ports.html"
    f.write_text(entier(f), encoding="utf-8")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dossier = Path(args[0]) if args else tete_page.SITE
    if "--recoller" in sys.argv:
        recoller(dossier)
    else:
        r = passer(dossier)
        for k, v in sorted(r["pages"].items()):
            print(f"{v:>9}  {k}")
        print("au-dessus de 400 000 :", r["trop_lourdes"] or "aucune")
        sys.exit(1 if r["trop_lourdes"] else 0)
