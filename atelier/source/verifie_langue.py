#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""verifie_langue.py — compte le TEXTE manquant d'une langue, famille par famille (règle du 27/11/2026).

Usage :
  python3 scripts/verifie_langue.py <code> [--complet]   détail par famille ; --complet : sortie 0 si aucun texte manquant, 1 sinon
  python3 scripts/verifie_langue.py --table              une ligne par code (texte brut, nombres seuls) et écrit
                                                          cache/rhum/langues-manquantes.json
Colonnes de --table : code textes lexique_mots interface pages schemas jsonld hreflang
  textes = total de tous les textes manquants (mots + définitions du lexique compris).

Ce qui est compté (jamais un simple marqueur) :
  interface      clés des dictionnaires UI de chaque générateur (+ libellés fr/en/... de site_blocks) absentes dans <code>
  lexique_mots   termes de lexique.json sans mot <code> ; lexique_defs : sans définition <code> (+ phrase de cours si le champ existe)
  pages          pages multilingues du site sans la langue ; pages à copies monolingues « *-xx.html » sans copie <code>
  schemas        légendes / textes de schémas (dicts par langue des données de bateaux, simulateur) + equivalences.json
  jsonld         copies monolingues dont og:locale / JSON-LD inLanguage ne portent pas leur propre langue
  hreflang       pages à alternates sans hreflang <code> + sitemap sans hreflang <code>
  bateaux        fiches de site/bateaux/ (tâche 41) : chaque page doit avoir sélecteur (data-lang), hreflang, bloc de texte
                 <code> sans phrase française, JSON-LD inLanguage, et sitemap-bateaux.xml son hreflang. Compté dans « pages ».
  ports, stories ports.html, site/ports/ et site/stories/ (tâche 42) : data-lang, hreflang, script de langue, aucun texte
                 visible ni attribut sans traduction (hors noms propres et texte libre masqué), titre et chapô des fiches,
                 textes des scripts, sitemaps. Contrôle de scripts/ports_i18n.py. Compté dans « pages ».
Une autre page servie dans une seule langue n'est comparée qu'à elle-même : jamais un trou.
Ce script mesure ; il ne bloque pas la publication.
"""
import ast
import html
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE_DEPOT = ICI.parent
SITE = RACINE_DEPOT / "projets" / "sailingmore" / "site"
SERVIES = ["fr", "en", "de", "it", "es", "pt"]
CIBLES = ["nl", "el", "hr", "sv", "da", "no", "pl", "tr"]
TOUS = SERVIES + CIBLES
OG = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES", "pt": "pt_PT", "pl": "pl_PL",
      "nl": "nl_NL", "el": "el_GR", "hr": "hr_HR", "sv": "sv_SE", "da": "da_DK", "no": "nb_NO", "tr": "tr_TR"}
GENERATEURS_UI = ["bateaux_i18n", "bateaux_page", "comparatif_stages_page", "equivalences_page", "lexique_page", "regles_page",
                  "securite_page", "simulateur_donnees", "stages_page"]
FICHIERS_SCHEMAS = ["bateaux_dessins", "bateaux_dessins2", "bateaux_rendu", "bateaux_mots", "simulateur_donnees"]
COPIE = re.compile(r"-(%s)\.html$" % "|".join(TOUS))


# ---------- dictionnaires par langue (AST, sans exécuter les générateurs) ----------
def _cles(n):
    if isinstance(n, ast.Dict) and all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in n.keys if k):
        return {k.value: v for k, v in zip(n.keys, n.values) if k}
    return None


def _manque_dict(noeud, code, interface):
    """Compte les textes manquants dans les dicts par langue d'un arbre AST. Renvoie (manquants, total_unites)."""
    man = 0
    pile = [noeud]
    while pile:
        n = pile.pop()
        d = _cles(n) if isinstance(n, ast.Dict) else None
        if d and "fr" in d and "en" in d and set(d) <= set(TOUS) | {"bzh"}:
            # référence = clés de « en » : une clé propre au français (ex. « desole ») n'est pas due aux autres langues
            ref = _cles(d["en"]) if isinstance(d["en"], ast.Dict) else None
            if ref is not None:  # dict d'interface : {lang: {cle: texte}}
                cur = _cles(d[code]) if code in d and isinstance(d[code], ast.Dict) else {}
                man += len([c for c in ref if c not in (cur or {})])
            else:  # feuille : {lang: texte}
                if code not in d:
                    man += 1
            continue
        pile.extend(ast.iter_child_nodes(n))
    return man


def _arbre(nom):
    p = ICI / (nom + ".py")
    return ast.parse(p.read_text(encoding="utf-8")) if p.exists() else None


def interface(code):
    total, detail = 0, {}
    for nom in GENERATEURS_UI:
        arbre = _arbre(nom)
        if arbre is None:
            continue
        n = 0
        for st in arbre.body:
            if isinstance(st, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("UI", "ui") for t in st.targets):
                n += _manque_dict(st.value, code, True)
        if n:
            detail[nom] = n
        total += n
    sb = _arbre("site_blocks")
    if sb is not None:
        n = 0
        for st in sb.body:
            if isinstance(st, ast.Assign):
                n += _manque_dict(st.value, code, True)
            elif isinstance(st, ast.FunctionDef):
                n += sum(_manque_dict(x, code, True) for x in ast.walk(st) if isinstance(x, ast.Assign))
        if n:
            detail["site_blocks"] = n
        total += n
    return total, detail


def schemas(code):
    total, detail = 0, {}
    for nom in FICHIERS_SCHEMAS:
        arbre = _arbre(nom)
        if arbre is None:
            continue
        n = 0
        for st in arbre.body:
            if isinstance(st, ast.Assign) and not any(isinstance(t, ast.Name) and t.id in ("UI", "ui") for t in st.targets):
                n += _manque_dict(st.value, code, False)
        if n:
            detail[nom] = n
        total += n
    # equivalences.json : chaque texte porté par une correspondance, par langue
    eq = RACINE_DEPOT / "projets" / "sailingmore" / "equivalences.json"
    n = 0
    if eq.exists():
        for c in json.loads(eq.read_text(encoding="utf-8")).get("correspondances", []):
            for champ, v in c.items():
                if isinstance(v, dict) and "fr" in v and not v.get(code):
                    n += 1
    if n:
        detail["equivalences.json"] = n
    return total + n, detail


def lexique(code):
    d = json.loads((RACINE_DEPOT / "projets" / "sailingmore" / "lexique.json").read_text(encoding="utf-8"))
    mots = defs = phr = 0
    for th in d["themes"]:
        for t in th["termes"]:
            if not (t.get("mot") or {}).get(code):
                mots += 1
            if not (t.get("def") or {}).get(code):
                defs += 1
            for champ in ("phrase_cours", "cours"):
                if isinstance(t.get(champ), dict) and not t[champ].get(code):
                    phr += 1
    return mots, defs, phr


# ---------- pages ----------
def pages_et_balises(code):
    """pages, jsonld, hreflang, détail. Une page monolingue n'est comparée qu'à elle-même."""
    bases, copies = {}, {}
    for p in SITE.glob("*.html"):
        m = COPIE.search(p.name)
        if m:
            copies.setdefault(p.name[: m.start()] + ".html", {})[m.group(1)] = p
        else:
            bases[p.name] = p
    pages = jsonld = hreflang = 0
    detail = {}
    for nom, p in sorted(bases.items()):
        t = p.read_text(encoding="utf-8", errors="replace")
        fam = re.split(r"[-.]", nom)[0]
        # multilingue = au moins deux langues au sélecteur ; « auto + fr » seul = page servie en une langue
        multi = 'data-lang="fr"' in t and 'data-lang="en"' in t
        if nom in copies:  # famille à copies monolingues
            if code != "fr" and code not in copies[nom]:
                pages += 1
                detail[fam] = detail.get(fam, 0) + 1
            # alternates : comparés seulement si la page en porte (cours.html n'en porte aucun : signalé au rapport)
            if code != "fr" and 'rel="alternate" hreflang=' in t and 'hreflang="%s"' % code not in t:
                hreflang += 1
        elif multi and code != "fr" and 'data-lang="%s"' % code not in t:
            pages += 1
            detail[fam] = detail.get(fam, 0) + 1
    for nom, cp in copies.items():
        p = cp.get(code)
        if p is None:
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        if not re.search(r'og:locale"[^>]*content="%s' % OG[code], t) or '"inLanguage"' in t and not re.search(r'"inLanguage"\s*:\s*"%s' % code, t):
            jsonld += 1
        if 'hreflang="%s"' % code not in t and code != "fr":
            hreflang += 1
    sm = SITE / "sitemap.xml"
    if sm.exists():
        t = sm.read_text(encoding="utf-8", errors="replace")
        if code != "fr" and not re.search(r'hreflang="%s"' % code, t) and re.search(r'hreflang="(%s)"' % "|".join(SERVIES), t):
            hreflang += 1
        elif code != "fr" and code not in OG:
            hreflang += 1
    return pages, jsonld, hreflang, detail


# ---------- fiches bateaux ----------
# mots qui n'existent que dans une phrase française ; cherchés dans le texte affiché, hors noms propres, liens-sources et citations
FRANCAIS = re.compile(r"\b(longueur|largeur|tirant|chantier|voilier|bateaux?|selon|déplacement|écarts?|relevée?|fiches?|cotes|grand-voile|"
                      r"voilure|lest|publiée?|également|aussi|toutes|écartée|construit|dessiné|produit à|mentions|fiabilité|"
                      r"moyenne|tailles|voisines|constructeur|architecte|le|les|des|est|une|avec|sur|dans|pour)\b", re.I)


def phrases_francaises(h, propres):
    h = re.sub(r"<(figcaption)>[^<]*?,", r"<\1>", h)          # auteur de la photo : nom propre
    h = re.sub(r'<a [^>]*rel="nofollow noopener">.*?</a>|<h2 id="c\d+">.*?</h2>|<a href="#c\d+">.*?</a>', " ", h, flags=re.S)
    h = re.sub(r"<li><a href=\"[a-z0-9-]+\.html\">.*?</a>", " ", h)   # noms de bateaux du maillage
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[«“„‹][^»”“]*[»”“]|https?://\S+|\b(?:[\w-]+\.)+(?:com|org|net|fr|ch|de)\b(/\S*)?", " ", t)
    for n in sorted(propres, key=len, reverse=True):
        t = t.replace(n, " ")
    # « le », « des »… existent ailleurs (italien « le », allemand « des ») : eux seuls ne suffisent pas
    mots = [m.group(0).lower() for m in FRANCAIS.finditer(t)]
    ambigus = {"le", "les", "des", "est", "une", "sur", "dans", "pour", "avec", "lest"}
    return [m for m in mots if m not in ambigus]


def fiches_bateaux(code):
    """(trous, détail). Lit les pages construites, pas les dictionnaires."""
    dossier = SITE / "bateaux"
    if not dossier.is_dir():
        return 0, {}
    d = json.loads((SITE / "bateaux-fiches.json").read_text(encoding="utf-8"))
    propres = set()
    for b in d["bateaux"]:
        for v in [b.get("nom"), b.get("constructeur"), b.get("architecte"), b.get("architect"), *(b.get("autres_constructeurs") or [])]:
            if v:
                propres.add(v)
                propres.update(x for x in re.split(r" et |, ", v) if len(x) > 3)
        propres.update(i.get("auteur", "") for i in b.get("images") or [] if i.get("auteur"))
    propres |= {"Voiles et Voiliers", "Banque Populaire V", "Bateaux.com", "Sailing More"}
    detail, n = {}, 0

    def trou(quoi, nom):
        nonlocal n
        n += 1
        detail[quoi] = detail.get(quoi, 0) + 1
        if detail[quoi] <= 3:
            print(f"  trou {quoi} : bateaux/{nom}", file=sys.stderr)
    for p in sorted(dossier.glob("*.html")):
        t = p.read_text(encoding="utf-8")
        if '<meta http-equiv="refresh" content="0;' in t and re.search(r'name="robots" content="noindex', t):
            continue          # renvoi immédiat d'une fiche en doublon (habillé par les passes) : rien à lire
        if f'data-lang="{code}"' not in t:
            trou("sans data-lang", p.name)
        if f'hreflang="{code}"' not in t:
            trou("sans hreflang", p.name)
        ld = re.search(r'id="ld">(.*?)</script>', t, re.S)
        if not ld or json.loads(ld.group(1)).get("inLanguage") != "fr" or 'src="/js/fiches-bateaux.js"' not in t:
            trou("JSON-LD ou script de langue", p.name)
        if code == "fr":
            continue
        bloc = re.search(r'id="i18n">(.*?)</script>', t, re.S)
        x = json.loads(bloc.group(1)).get(code) if bloc else None
        if not x:
            trou("texte absent", p.name)
            continue
        affiche = x.get("h") or " ".join(x.get("z", {}).values())
        fr = phrases_francaises(" ".join([x.get("t", ""), x.get("d", ""), affiche]), propres)
        if fr:
            trou("phrase française", f"{p.name} ({', '.join(fr[:4])})")
    if code != "fr":
        js = (SITE / "js" / "fiches-bateaux.js")
        if not js.exists() or f'"{code}": {{"stages.html"' not in js.read_text(encoding="utf-8"):
            trou("barre non traduite", "js/fiches-bateaux.js")
        sm = SITE / "sitemap-bateaux.xml"
        urls = re.findall(r"<url>.*?</url>", sm.read_text(encoding="utf-8"), re.S) if sm.exists() else []
        for u in urls:
            if f'hreflang="{code}"' not in u:
                trou("sitemap sans hreflang", "sitemap-bateaux.xml")
    return n, {f"bateaux · {k}": v for k, v in detail.items()}


def ports_et_stories(code):
    """(trous, détail) : ports.html, site/ports/ et site/stories/ (tâche 42). Lit les pages construites."""
    sys.path.insert(0, str(ICI))
    import decoupe_index
    import ports_i18n
    detail, n = {}, 0

    def trou(quoi, ou):
        nonlocal n
        n += 1
        detail[quoi] = detail.get(quoi, 0) + 1
        if detail[quoi] <= 3:
            print(f"  trou {quoi} : {ou}", file=sys.stderr)
    for rel in ports_i18n.pages(SITE):
        fam = "stories" if rel.startswith("stories/") else "ports"
        try:
            page = decoupe_index.entier(SITE / rel) if rel == "ports.html" else (SITE / rel).read_text(encoding="utf-8")
            trous = ports_i18n.controle(page, rel, code)
        except Exception as e:
            trous = [("page illisible", repr(e))]
        for quoi, x in trous:
            trou(f"{fam} · {quoi}", f"{rel} {x}".strip())
    if code != "fr":
        js = SITE / "js" / "ports-langues.js"
        if not js.exists() or js.read_text(encoding="utf-8") != ports_i18n.script_partage():
            trou("ports · script partagé absent ou périmé", "js/ports-langues.js")
        for sm in list(SITE.glob("sitemap-ports*.xml")) + [SITE / "sitemap.xml"]:
            for loc, reste in re.findall(r"<url><loc>([^<]+)</loc>(.*?)</url>", sm.read_text(encoding="utf-8"), re.S):
                if re.match(r"https://sailingmore\.fr/(?:ports\.html$|ports(?:/|$)|stories/)", loc) and f'hreflang="{code}"' not in reste:
                    trou("sitemap des ports et stories sans hreflang", f"{sm.name} {loc}")
    return n, detail


def mesure(code):
    ui, d_ui = interface(code)
    sc, d_sc = schemas(code)
    mots, defs, phr = lexique(code)
    pg, ld, hl, d_pg = pages_et_balises(code)
    if code in SERVIES:        # les langues non ouvertes comptent leurs textes (interface), pas 1671 pages une à une
        nb, d_nb = fiches_bateaux(code)
        pg += nb
        d_pg.update(d_nb)
        nb, d_nb = ports_et_stories(code)
        pg += nb
        d_pg.update(d_nb)
    textes = ui + sc + mots + defs + phr + pg + ld + hl
    return {"code": code, "textes": textes, "lexique_mots": mots, "interface": ui, "pages": pg, "schemas": sc,
            "jsonld": ld, "hreflang": hl, "lexique_defs": defs, "lexique_phrases": phr,
            "detail": {"interface": d_ui, "schemas": d_sc, "pages": d_pg}}


COLS = ["textes", "lexique_mots", "interface", "pages", "schemas", "jsonld", "hreflang"]


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if "--table" in args:
        res = [mesure(c) for c in TOUS]
        for r in res:
            print(r["code"], *[r[c] for c in COLS])
        out = RACINE_DEPOT / "cache" / "rhum" / "langues-manquantes.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({r["code"]: {k: v for k, v in r.items() if k != "code"} for r in res},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        return 0
    code = args[0]
    if code not in TOUS:
        print(f"code inconnu : {code}")
        return 2
    r = mesure(code)
    try:
        sys.path.insert(0, str(ICI))
        import site_blocks
        print(f"{code} dans LANGUES_PRETES : {code in site_blocks.LANGUES_PRETES}")
    except Exception as e:
        print(f"(site_blocks non importable : {e})")
    for k in COLS[1:] + ["lexique_defs", "lexique_phrases"]:
        print(f"{k:16} {r[k]}")
    for fam, det in r["detail"].items():
        for cle, n in sorted(det.items()):
            print(f"  {fam}: {cle} = {n}")
    print(f"{r['textes']} texte(s) manquant(s) en {code}")
    return 0 if r["textes"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
