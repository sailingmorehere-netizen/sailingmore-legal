#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Les cours des autres glisses (tâche 37, 29/11/2026) : kite, wing foil, paddle, planche à voile, pump foil.

Une page par discipline et par langue : `cours-<slug>.html` (fr) et `cours-<slug>-<l>.html` (en, de, it, es, pt),
soit 30 pages. Les textes vivent dans les modules `cours_glisse_<discipline>.py` (CHAPITRES / TEXTES) ; ce
module-ci est le moteur : il importe de `cours_page.py` (qu'il ne modifie pas) `_l`, `_e`, `_txt`,
`_encart_stage`, `LANGUES` et les CSS des schémas, et reprend le gabarit d'une page de chapitre déjà
construite par `decoupe_cours.py` (en-tête, détecteur de langue, menu) pour que ces pages aient exactement
la même enveloppe que les autres cours.

Ce que le moteur écrit, en plus des 30 pages :
  - la famille « Les autres glisses » dans l'entrée de cours.html et de cours-<l>.html (marqueurs
    `<!--glisse-debut-->` / `<!--glisse-fin-->`, idempotent) ;
  - les 30 lignes du sitemap (sans doublon) ;
  - le miroir `cours.html` à la racine de la copie, comme `decoupe_cours.py`.
Il est appelé à la fin de `decoupe_cours.py` (qui reconstruit sommaires et sitemap) : l'ordre est donc le bon
à chaque reconstruction. À la main : `python3 scripts/cours_glisse.py --ecrire`.

RÈGLE D'ÉDITION (identifiants de passage, comme cours_page.py) : chaque paragraphe porte
`<p id="p-<id du chapitre>-<langue>-<n>">` ; pour ne pas décaler les propositions des moniteurs, on ajoute un
paragraphe À LA FIN de la liste, on n'en insère pas au milieu.
"""
from __future__ import annotations

import html as _html
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cours_page import (LANGUES, RACINE, SITE, _css_schemas, _e, _encart_stage, _l, _txt, verifier)  # noqa: E402,F401

BASE = "https://sailingmore.fr/"
LOCALE = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES", "pt": "pt_PT"}
ACCUEIL = {"fr": "Accueil", "en": "Home", "de": "Startseite", "it": "Home", "es": "Inicio", "pt": "Início"}
GABARIT = "cours-le-vent-et-les-allures"  # page de chapitre dont on reprend l'enveloppe (en-tête, menu, détecteur)
MARQUE_DEBUT, MARQUE_FIN = "<!--glisse-debut-->", "<!--glisse-fin-->"

FAMILLE = {
    "t": _l("Les autres glisses", "The other gliding sports", "Gli altri sport di scivolamento",
            "Los otros deportes de deslizamiento", "Os outros desportos de deslize", "Die anderen Gleitsportarten"),
    "s": _l("Kite, wing foil, paddle, planche à voile, pump foil : le vent et l'eau, sans bateau.",
            "Kite, wing foil, paddle, windsurf, pump foil: wind and water, without a boat.",
            "Kite, wing foil, paddle, windsurf, pump foil: vento e acqua, senza barca.",
            "Kite, wing foil, paddle, windsurf, pump foil: viento y agua, sin barco.",
            "Kite, wing foil, paddle, windsurf, pump foil: vento e água, sem barco.",
            "Kite, Wing-Foil, Paddle, Windsurfen, Pumpfoil: Wind und Wasser, ohne Boot."),
}
UI = {
    "sommaire": _l("Sommaire", "Contents", "Indice", "Índice", "Índice", "Inhalt"),
    "exo": _l("Exercice", "Exercise", "Esercizio", "Ejercicio", "Exercício", "Übung"),
    "corr": _l("Correction", "Answer", "Soluzione", "Solución", "Resolução", "Lösung"),
    "haut": _l("↑ Sommaire", "↑ Contents", "↑ Indice", "↑ Índice", "↑ Índice", "↑ Inhalt"),
    "tous": _l("Tous les cours", "All courses", "Tutti i corsi", "Todos los cursos", "Todos os cursos", "Alle Kurse"),
    "lire": _l("Lire le cours", "Read the course", "Leggi il corso", "Leer el curso", "Ler o curso", "Kurs lesen"),
    "chap": _l("{n} chapitres, un exercice corrigé par chapitre.", "{n} chapters, one worked exercise per chapter.",
               "{n} capitoli, un esercizio corretto per capitolo.", "{n} capítulos, un ejercicio corregido por capítulo.",
               "{n} capítulos, um exercício corrigido por capítulo.", "{n} Kapitel, je Kapitel eine Übung mit Lösung."),
    "note": _l(
        "Cours d'initiation, écrit pour accompagner un moniteur, pas pour le remplacer : ni ce texte ni un livre ne remplacent une première séance encadrée. Le règlement de votre pays et les consignes de votre école priment sur ce cours. Les textes sont en cours de relecture par des moniteurs ; en cas de doute, suivez votre moniteur.",
        "An introductory course, written to go with an instructor, not to replace one: neither this text nor a book replaces a first supervised session. The rules of your country and your school's instructions take precedence over this course. The texts are being reviewed by instructors; if in doubt, follow your instructor.",
        "Corso di iniziazione, scritto per affiancare un istruttore, non per sostituirlo: né questo testo né un libro sostituiscono una prima sessione con un istruttore. Il regolamento del vostro Paese e le istruzioni della scuola prevalgono su questo corso. I testi sono in revisione da parte di istruttori; nel dubbio, seguite il vostro istruttore.",
        "Curso de iniciación, escrito para acompañar a un monitor, no para sustituirlo: ni este texto ni un libro sustituyen una primera sesión supervisada. La normativa de su país y las instrucciones de su escuela prevalecen sobre este curso. Los textos están siendo revisados por monitores; en caso de duda, siga a su monitor.",
        "Curso de iniciação, escrito para acompanhar um monitor, não para o substituir: nem este texto nem um livro substituem uma primeira sessão acompanhada. A regulamentação do seu país e as instruções da sua escola prevalecem sobre este curso. Os textos estão a ser revistos por monitores; em caso de dúvida, siga o seu monitor.",
        "Einführungskurs, geschrieben als Begleitung eines Lehrers, nicht als Ersatz: weder dieser Text noch ein Buch ersetzt eine erste betreute Stunde. Die Vorschriften Ihres Landes und die Anweisungen Ihrer Schule gehen diesem Kurs vor. Die Texte werden von Lehrern überprüft; im Zweifel folgen Sie Ihrem Lehrer."),
}

# Pictogrammes au trait, 24 × 24 (même style que ICONES de cours_page.py).
ICONES = {
    "kite": '<path d="M12 2l6 6-6 9-6-9zM12 2v15M12 17c-2 2-2 3 0 5"/>',
    "wingfoil": '<path d="M3 10c4-6 12-6 18 0-6 1-12 1-18 0zM12 12v8M8 21h8"/>',
    "paddle": '<path d="M16 3l5 5M8 11l5 5M3 21l9-9M14 6l4 4-6 6-4-4z"/>',
    "planche": '<path d="M12 3v14M12 4c5 2 7 6 7 11h-7M3 20h18l-2 2H5z"/>',
    "pumpfoil": '<path d="M4 8h16M12 8v10M6 18h12M3 5c3 2 6 2 9 0s6-2 9 0"/>',
}

DISCIPLINES = ["kite", "wingfoil", "paddle", "planche", "pumpfoil"]  # l'ordre de la tâche
SLUG = {d: f"cours-{d}" for d in DISCIPLINES}

TEXTES: dict = {}   # TEXTES[discipline] = {"meta": {...}, "chapitres": [(id, {lang: (t, [p...], q, a)})]}
CHAPITRES: dict = {}  # CHAPITRES[discipline] = [id, ...]


def C(cid, fr, en, it, es, pt, de):
    """Un chapitre : un tuple (titre, [paragraphes], question, correction) par langue."""
    return (cid, {"fr": fr, "en": en, "it": it, "es": es, "pt": pt, "de": de})


def charger() -> None:
    import importlib
    for d in DISCIPLINES:
        m = importlib.import_module(f"cours_glisse_{d}")
        TEXTES[d] = {"meta": m.META, "chapitres": m.CHAPITRES}
        CHAPITRES[d] = [c[0] for c in m.CHAPITRES]


def verifier_glisse() -> None:
    """Huit à dix chapitres, six langues, aucun champ vide, titres de page présents : sinon rien ne s'écrit."""
    for d in DISCIPLINES:
        t = TEXTES[d]
        if not 8 <= len(t["chapitres"]) <= 10:
            raise ValueError(f"{d} : {len(t['chapitres'])} chapitres (8 à 10 attendus)")
        for k in ("titre", "carte", "intro", "desc"):
            for l in LANGUES:
                if not t["meta"].get(k, {}).get(l):
                    raise ValueError(f"{d} : meta {k}/{l} vide")
        for cid, langs in t["chapitres"]:
            for l in LANGUES:
                if l not in langs:
                    raise ValueError(f"{d}/{cid} : langue {l} absente")
                ti, ps, q, a = langs[l]
                if not (ti and ps and q and a and all(ps)):
                    raise ValueError(f"{d}/{cid}/{l} : champ vide")
            n = {len(langs[l][1]) for l in LANGUES}
            if len(n) != 1:
                raise ValueError(f"{d}/{cid} : nombre de paragraphes différent selon la langue {sorted(n)}")


def fichier(d: str, l: str) -> str:
    return f"{SLUG[d]}.html" if l == "fr" else f"{SLUG[d]}-{l}.html"


def index_page(l: str) -> str:
    return "cours.html" if l == "fr" else f"cours-{l}.html"


# ── Rendu d'une page ─────────────────────────────────────────────────────────────────────────────────
def _chapitre(d: str, n: int, cid: str, langs: dict, l: str) -> str:
    ti, ps, q, a = langs[l]
    corps = "".join(f'<p id="p-{cid}-{l}-{i}">{_txt(p)}</p>' for i, p in enumerate(ps, 1))
    exo = (f'<div class="exo"><h3>{_e(UI["exo"][l])}</h3><p>{_txt(q)}</p>'
           f'<details><summary>{_e(UI["corr"][l])}</summary><p>{_txt(a)}</p></details></div>')
    return (f'<section class="chap" id="ch{n}-{l}"><h2><span class="no">{n}</span>{_e(ti)}</h2>'
            f'{corps}{exo}<p><a class="haut-lien" href="#sommaire-{l}">{_e(UI["haut"][l])}</a></p></section>')


def corps_page(d: str, l: str) -> str:
    t = TEXTES[d]
    m = t["meta"]
    chs = t["chapitres"]
    lis = "".join(f'<li><a href="#ch{i}-{l}">{_e(c[1][l][0])}</a></li>' for i, c in enumerate(chs, 1))
    intro = m["intro"][l] + " " + UI["chap"][l].replace("{n}", str(len(chs)))
    chapitres = "\n".join(_chapitre(d, i, c[0], c[1], l) for i, c in enumerate(chs, 1))
    nav = (f'<nav class="cours-nav" aria-label="{_e(m["titre"][l])}"><span></span>'
           f'<a href="{index_page(l)}">{_e(UI["tous"][l])}</a><span></span></nav>')
    return (f'<div data-l="{l}">\n<h1>{_e(m["titre"][l])}</h1>\n<p class="intro">{_e(intro)}</p>\n'
            f'<nav class="sommaire" id="sommaire-{l}" aria-label="{_e(UI["sommaire"][l])}">'
            f'<details open><summary>{_e(UI["sommaire"][l])}</summary><ol>{lis}</ol></details></nav>\n'
            f'{chapitres}\n{_encart_stage(l)}\n{nav}\n<p class="note">{_e(UI["note"][l])}</p>\n</div>')


def _gabarit(l: str) -> tuple[str, str, dict]:
    """(en-tête, queue, organisation JSON-LD) repris de la page de chapitre gabarit dans la langue l."""
    nom = f"{GABARIT}.html" if l == "fr" else f"{GABARIT}-{l}.html"
    src = (SITE / nom).read_text(encoding="utf-8")
    i = src.find('<div class="page">')
    j = src.rfind("</div>\n</div>\n")
    if i < 0 or j < 0:
        raise ValueError(f"gabarit {nom} : structure inattendue")
    tete, queue = src[:i], src[j + len("</div>\n</div>\n"):]
    org = {}
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', tete, re.S)
    if m:
        for el in json.loads(m.group(1)).get("@graph", []):
            if el.get("@type") == "Organization":
                org = el
    return tete, queue, org


def _sub1(pat: str, rep: str, s: str, flags: int = 0) -> str:
    out, n = re.subn(pat, lambda _m: rep, s, count=1, flags=flags)
    if n != 1:
        raise ValueError(f"gabarit : motif absent {pat[:50]}")
    return out


def page(d: str, l: str) -> str:
    t = TEXTES[d]
    m = t["meta"]
    tete, queue, org = _gabarit(l)
    nom = fichier(d, l)
    titre = f'{m["titre"][l]} | Sailing More'
    desc = m["desc"][l]
    e = lambda x: _html.escape(x, quote=True)  # noqa: E731
    h = _sub1(r"<title>.*?</title>", f"<title>{e(titre)}</title>", tete, re.S)
    h = _sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', h)
    h = _sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(titre)}">', h)
    h = _sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', h)
    h = _sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{BASE}{nom}">', h)
    h = _sub1(r'<meta property="og:locale" content="[^"]*">', f'<meta property="og:locale" content="{LOCALE[l]}">', h)
    hl = "".join(f'<link rel="alternate" hreflang="{x}" href="{BASE}{fichier(d, x)}">' for x in LANGUES)
    hl += f'<link rel="alternate" hreflang="x-default" href="{BASE}{fichier(d, "fr")}">'
    h = _sub1(r'<link rel="canonical" href="[^"]*">(?:<link rel="alternate"[^>]*>)*',
              f'<link rel="canonical" href="{BASE}{nom}">{hl}', h)
    alt = {x: fichier(d, x) for x in LANGUES}
    h = _sub1(r"window\.SM_ALT=\{[^}]*\}", "window.SM_ALT=" + json.dumps(alt, separators=(",", ":")), h)
    qa = [(c[1][l][2], c[1][l][3]) for c in t["chapitres"]]
    graphe = [{"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": ACCUEIL[l], "item": BASE},
        {"@type": "ListItem", "position": 2, "name": m["titre"][l], "item": BASE + nom}]},
        {"@type": "FAQPage", "inLanguage": l, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}]
    if org:
        graphe.append(org)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graphe}, ensure_ascii=False, separators=(",", ":"))
    h = _sub1(r'<script type="application/ld\+json">.*?</script>', f'<script type="application/ld+json">{ld}</script>', h, re.S)
    return h + f'<div class="page">\n{corps_page(d, l)}\n</div>\n' + queue


# ── La famille, posée dans les sommaires ─────────────────────────────────────────────────────────────
def _carre(d: str, l: str) -> str:
    m = TEXTES[d]["meta"]
    svg = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" '
           'stroke-linecap="round" stroke-linejoin="round">' + ICONES[d] + "</svg>")
    return (f'<a class="case" href="{fichier(d, l)}">{svg}<b>{_e(m["titre"][l])}</b>'
            f'<span class="l">{_e(m["carte"][l])}</span><span class="v">{_e(UI["lire"][l])}</span></a>')


def bloc_famille(l: str) -> str:
    cartes = "".join(_carre(d, l) for d in DISCIPLINES)
    return (f'{MARQUE_DEBUT}<div class="famille" id="glisses-{l}"><h3>{_e(FAMILLE["t"][l])}</h3>'
            f'<p class="sous-fam">{_e(FAMILLE["s"][l])}</p><div class="cases">{cartes}</div></div>{MARQUE_FIN}')


def poser_famille(dossier: Path, l: str) -> bool:
    f = dossier / index_page(l)
    if not f.exists():
        return False
    s = f.read_text(encoding="utf-8")
    s = re.sub(re.escape(MARQUE_DEBUT) + r".*?" + re.escape(MARQUE_FIN), "", s, flags=re.S)
    i = s.find(f'<section class="entree" id="entree-{l}"')
    if i < 0:
        raise ValueError(f"{f.name} : section d'entrée absente")
    j = s.find("</section>", i)
    s = s[:j] + bloc_famille(l) + s[j:]
    f.write_text(s, encoding="utf-8")
    return True


def sitemap(dossier: Path, noms: list[str]) -> int:
    f = dossier / "sitemap.xml"
    if not f.exists():
        return 0
    sm = f.read_text(encoding="utf-8")
    mm = re.search(r"<url><loc>%scours\.html</loc><lastmod>([^<]*)</lastmod></url>\n" % re.escape(BASE), sm)
    if not mm:
        return 0
    sm = re.sub(r"<url><loc>%scours-(?:%s)(?:-[a-z]{2})?\.html</loc>[^\n]*\n" % (re.escape(BASE), "|".join(DISCIPLINES)), "", sm)
    lignes = "".join(f"<url><loc>{BASE}{n}</loc><lastmod>{mm.group(1)}</lastmod></url>\n" for n in noms)
    sm = sm.replace(mm.group(0), mm.group(0) + lignes, 1)
    f.write_text(sm, encoding="utf-8")
    return len(noms)


def ecrire_pages(dossier: Path = SITE) -> list[str]:
    charger()
    verifier_glisse()
    ecrites = []
    for d in DISCIPLINES:
        for l in LANGUES:
            (dossier / fichier(d, l)).write_text(page(d, l), encoding="utf-8")
            ecrites.append(fichier(d, l))
    for l in LANGUES:
        poser_famille(dossier, l)
    sitemap(dossier, ecrites)
    if (dossier / "cours.html").exists() and dossier.resolve() == SITE.resolve():
        shutil.copyfile(dossier / "cours.html", RACINE / "cours.html")  # miroir lu par le critère, comme decoupe_cours.py
    return ecrites


def main() -> int:
    if "--ecrire" not in sys.argv:
        print(__doc__)
        return 0
    n = ecrire_pages(SITE)
    print(f"{len(n)} pages écrites · {len(DISCIPLINES)} disciplines · {len(LANGUES)} langues")
    return 0


if __name__ == "__main__":
    sys.exit(main())
