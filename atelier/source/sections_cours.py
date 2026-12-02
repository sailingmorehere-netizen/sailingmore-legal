#!/usr/bin/env python3
# © Sailing More — le menu du 26/11/2026 appliqué au site (tâche 71, lot 3).
"""Règles de course et simulateur deviennent des sections des cours ; carte et jeux ne sont plus liés.

Passe appelée par `accueil_site.sortir_le_site`, après la tête de page et avant le sitemap. Idempotente.
- écrit `cours-regles-de-course.html` et `cours-simulateur.html` d'après les pages fraîchement produites ;
- plus aucun lien du site vers les quatre anciennes adresses (les 301 vivent dans `site/.htaccess`) ;
- pose les sections `#regles-de-course` et `#simulateur` dans les sommaires des cours (six langues) ;
- fait citer les règles par `regates.html`.

    python3 scripts/sections_cours.py     # passe sur le site de la copie
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402

DEPLACEES = {"regles-de-course.html": "cours-regles-de-course.html",
             "simulateur.html": "cours-simulateur.html"}
LANGUES = ["fr", "en", "de", "it", "es", "pt"]
# par langue : titre de la famille, (règles : titre, phrase), (simulateur : titre, phrase), « ouvrir »
T = {
    "fr": ("Règles et priorités", ("Règles de course", "Les règles résumées en clair, à chercher par numéro ou par mot."),
           ("Simulateur de priorités", "Des situations dessinées : qui doit s’écarter ?"), "Ouvrir"),
    "en": ("Rules and right of way", ("Racing rules", "The rules summed up in plain words, searchable by number or word."),
           ("Right-of-way simulator", "Drawn situations: who has to keep clear?"), "Open"),
    "de": ("Regeln und Vorfahrt", ("Wettfahrtregeln", "Die Regeln verständlich zusammengefasst, nach Nummer oder Wort durchsuchbar."),
           ("Vorfahrtsimulator", "Gezeichnete Situationen: Wer muss ausweichen?"), "Öffnen"),
    "it": ("Regole e precedenze", ("Regole di regata", "Le regole riassunte in chiaro, da cercare per numero o per parola."),
           ("Simulatore di precedenze", "Situazioni disegnate: chi deve lasciare strada?"), "Apri"),
    "es": ("Reglas y prioridades", ("Reglas de regata", "Las reglas resumidas con claridad, para buscar por número o por palabra."),
           ("Simulador de prioridades", "Situaciones dibujadas: ¿quién debe mantenerse separado?"), "Abrir"),
    "pt": ("Regras e prioridades", ("Regras de regata", "As regras resumidas com clareza, pesquisáveis por número ou palavra."),
           ("Simulador de prioridades", "Situações desenhadas: quem se deve afastar?"), "Abrir"),
}
# `lexique/regles-de-course.html` est la fiche d'un MOT : elle n'est ni déplacée ni redirigée.
_ANCIENNES = re.compile(r"(?<![\w-])(?<!lexique/)(regles-de-course|simulateur)\.html")
_DANS_LEXIQUE = re.compile(r"(?:(?<=\.\./)|(?<=sailingmore\.fr/)|(?<=[\"']/))(regles-de-course|simulateur)\.html")
_CARTE = re.compile(r'(href=\\?["\'](?:https://sailingmore\.fr/|/|\.\./)?)(?:(?:de|en|es|it|pt)/)?carte\.html')
# une adresse de dossier de langue (`de/simulateur.html`) vise la page unique de la racine
_DOSSIER = re.compile(r"(?<![\w-])(?:de|en|es|it|pt)/(?:cours-)?(regles-de-course|simulateur)\.html")
_JEUX = re.compile(r'href=(["\'])(?:https://sailingmore\.fr/|/|\.\./)?jeux\.html[^"\']*\1')
_BLOC = re.compile(r"<!--sections-menu-->.*?<!--/sections-menu-->\n?", re.S)


def liens(texte: str, sous_dossier: bool = False, lexique: bool = False) -> str:
    texte = _DOSSIER.sub(r"cours-\1.html", texte)
    texte = (_DANS_LEXIQUE if lexique else _ANCIENNES).sub(lambda m: DEPLACEES[m.group(0)], texte)
    texte = _CARTE.sub(r"\1ports.html", texte)
    texte = _JEUX.sub(r"href=\1/\1", texte)
    if sous_dossier:  # un lien relatif depuis `de/` viserait `de/cours-…`, qui n'existe pas
        texte = re.sub(r'(href=["\'])(cours-(?:regles-de-course|simulateur)\.html)', r"\1/\2", texte)
    return texte


def _section(l: str) -> str:
    famille, regles, simu, ouvrir = T[l]
    q = "" if l == "fr" else f"?lang={l}"
    cases = "".join(
        f'<a class="case" id="{ancre}" href="{page}{q}"><b>{t}</b><span class="l">{d}</span>'
        f'<span class="v">{ouvrir}</span></a>'
        for ancre, page, (t, d) in (("regles-de-course", "cours-regles-de-course.html", regles),
                                    ("simulateur", "cours-simulateur.html", simu)))
    # Les anciennes adresses arrivent en `?section=…` ; le navigateur garde leur ancre (#r10), qu'on
    # rend à la page déplacée.
    js = ('<script>(function(){var s=new URLSearchParams(location.search).get("section"),'
          'e=s&&document.getElementById(s);if(!e)return;if(location.hash){location.replace(e.getAttribute("href")'
          '+location.hash);return}e.scrollIntoView()})();</script>')
    return (f'<!--sections-menu--><section class="entree"><div class="famille"><h3>{famille}</h3>'
            f'<div class="cases">{cases}</div></div></section>{js}<!--/sections-menu-->\n')


def sommaire(html: str, l: str) -> str:
    html = _BLOC.sub("", html)
    html = html.replace('location.replace("cours-"+l+".html")}', 'location.replace("cours-"+l+".html"+location.search)}')
    if '<p class="note">' not in html:
        raise ValueError(f"sommaire des cours ({l}) sans <p class=\"note\"> : section non posée")
    return html.replace('<p class="note">', _section(l) + '<p class="note">', 1)


def regates(html: str) -> str:
    html = _BLOC.sub("", html)
    spans = "".join(f'<a data-regl="{l}" href="cours{"" if l == "fr" else "-" + l}.html#regles-de-course"'
                    f'{"" if l == "fr" else " hidden"}>{T[l][1][0]} →</a>' for l in LANGUES)
    js = ('<script>(function(){function f(){var l=window.smLangue?window.smLangue():"fr",'
          'a=document.querySelectorAll("[data-regl]"),ok=[].some.call(a,function(x){return x.getAttribute("data-regl")===l});'
          '[].forEach.call(a,function(x){x.hidden=x.getAttribute("data-regl")!==(ok?l:"fr")})}'
          'f();document.addEventListener("click",function(){setTimeout(f,50)});'
          'document.addEventListener("change",function(){setTimeout(f,50)})})();</script>')
    bloc = f'<!--sections-menu--><p style="text-align:center;margin:1.5rem 1rem">{spans}</p>{js}<!--/sections-menu-->\n'
    i = html.rfind("</main>")
    if i < 0:
        i = html.rfind("</body>")
    return html[:i] + bloc + html[i:]


def _ecrit(p: Path, avant: str, apres: str) -> int:
    if apres == avant:
        return 0
    p.write_text(apres, encoding="utf-8")
    return 1


def passer(site: Path) -> dict:
    n = 0
    for p in [*site.rglob("*.html"), *site.glob("*.js"), *site.glob("js/*.js"), *site.glob("feed.xml")]:
        t = p.read_text(encoding="utf-8", errors="surrogateescape")
        if "regles-de-course.html" in t or "simulateur.html" in t or "carte.html" in t or "jeux.html" in t:
            u = liens(t, p.parent.name in LANGUES, p.parent.name == "lexique")
            if u != t:
                p.write_text(u, encoding="utf-8", errors="surrogateescape")
                n += 1
    for ancienne, neuve in DEPLACEES.items():
        source = site / ancienne
        if source.exists():
            html = liens(source.read_text(encoding="utf-8"))
            (site / neuve).write_text(tete_page.appliquer(html, neuve, "fr"), encoding="utf-8")
    for l in LANGUES:
        p = site / ("cours.html" if l == "fr" else f"cours-{l}.html")
        if p.exists():
            t = p.read_text(encoding="utf-8")
            _ecrit(p, t, sommaire(t, l))
    p = site / "regates.html"
    if p.exists():
        t = p.read_text(encoding="utf-8")
        _ecrit(p, t, regates(t))
    return {"liens": n}


if __name__ == "__main__":
    print(passer(Path(__file__).resolve().parent.parent / "projets/sailingmore/site"))
