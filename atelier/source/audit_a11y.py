#!/usr/bin/env python3
"""Contrôle statique d'accessibilité (tâche 90) : les règles d'axe-core qui se lisent dans le HTML.

Ce n'est PAS axe-core : ni contraste calculé, ni contenu écrit par JavaScript, ni taille réelle des cibles.
Les noms de règles sont ceux d'axe, pour comparer avec son rapport.

    python3 scripts/audit_a11y.py [dossier] [--detail] [--tout]
Sort 1 s'il reste une erreur « serious » ou « critical » sur les pages témoins.
"""
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TEMOINS = ("index.html", "stages.html", "regates.html", "cours.html", "cours-la-meteo.html",
           "ecole-7seas.html", "bourse-equipiers.html", "bateaux/index.html", "lexique.html",
           "ports.html", "chants-de-marin.html", "annonceurs.html", "qui-sommes-nous.html")
GRAVITE = {"image-alt": "critical", "button-name": "critical", "label": "critical", "select-name": "critical",
           "meta-viewport": "critical", "link-name": "serious", "frame-title": "serious", "html-has-lang": "serious",
           "document-title": "serious", "svg-img-alt": "serious", "aria-hidden-focus": "serious",
           "nested-interactive": "serious", "listitem": "serious", "list": "serious", "heading-order": "moderate",
           "page-has-heading-one": "moderate", "bypass": "serious", "duplicate-id": "minor"}
VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Noeud:
    def __init__(self, tag, a, parent, ligne):
        self.tag, self.a, self.parent, self.ligne = tag, a, parent, ligne
        self.enfants = []

    def texte(self):
        """Nom tiré du contenu : texte, alt, aria-label, titre de SVG ; le contenu aria-hidden ne compte pas."""
        out = []
        for e in self.enfants:
            if isinstance(e, str):
                out.append(e)
            elif e.a.get("aria-hidden") != "true" and e.tag not in ("script", "style"):
                out.append(e.a.get("aria-label") or e.a.get("alt") or e.texte())
        return "".join(out).strip()

    def ancetres(self):
        p = self.parent
        while p:
            yield p
            p = p.parent


class Arbre(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine = Noeud("#", {}, None, 0)
        self.pile = [self.racine]
        self.tous = []

    def handle_starttag(self, tag, attrs):
        if tag in ("li", "p", "option") and self.pile[-1].tag == tag:
            self.pile.pop()
        n = Noeud(tag, {k: (v or "") for k, v in attrs}, self.pile[-1], self.getpos()[0])
        self.pile[-1].enfants.append(n)
        self.tous.append(n)
        if tag not in VIDES:
            self.pile.append(n)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VIDES:
            self.pile.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.pile) - 1, 0, -1):
            if self.pile[i].tag == tag:
                del self.pile[i:]
                return

    def handle_data(self, d):
        self.pile[-1].enfants.append(d)


def auditer(html):
    t = Arbre()
    t.feed(html)
    ids = {}
    for n in t.tous:
        if n.a.get("id"):
            ids.setdefault(n.a["id"], []).append(n)
    pour = {n.a["for"] for n in t.tous if n.tag == "label" and n.a.get("for")}
    erreurs = []

    def faux(regle, n, info=""):
        extrait = " ".join(f'{k}="{v[:40]}"' for k, v in list(n.a.items())[:4]) if n else ""
        erreurs.append((regle, n.ligne if n else 0, f"<{n.tag} {extrait}> {info}" if n else info))

    def nomme(n):
        if (n.a.get("aria-label") or "").strip() or (n.a.get("title") or "").strip():
            return True
        if any(i in ids for i in n.a.get("aria-labelledby", "").split()):
            return True
        return bool(n.texte())

    niveau = 0
    h1 = 0
    for n in t.tous:
        if any(p.tag in ("template", "noscript") for p in n.ancetres()):
            continue
        chaine = (n, *n.ancetres())
        # Non rendu (hidden, display:none) : axe l'ignore, et rien n'y reçoit le focus.
        if any("hidden" in p.a or "inert" in p.a or re.search(r"display\s*:\s*none", p.a.get("style", "")) for p in chaine):
            continue
        cache = any(p.a.get("aria-hidden") == "true" for p in chaine)
        focusable = ((n.tag == "a" and "href" in n.a) or n.tag in ("button", "select", "textarea", "summary")
                     or (n.tag == "input" and n.a.get("type") != "hidden"))
        if n.tag == "html" and not n.a.get("lang"):
            faux("html-has-lang", n)
        if n.tag == "meta" and n.a.get("name") == "viewport" and re.search(
                r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b", n.a.get("content", "")):
            faux("meta-viewport", n)
        if cache:
            if focusable and n.a.get("tabindex") != "-1":
                faux("aria-hidden-focus", n)
            continue
        if n.tag == "img" and "alt" not in n.a and n.a.get("role") not in ("presentation", "none") \
                and not n.a.get("aria-label"):
            faux("image-alt", n)
        if n.tag == "a" and "href" in n.a and not nomme(n):
            faux("link-name", n)
        if (n.tag == "button" or n.a.get("role") == "button") and not nomme(n):
            faux("button-name", n)
        if n.tag in ("input", "select", "textarea") and n.a.get("type") not in ("hidden", "submit", "button", "reset"):
            ok = (n.a.get("aria-label") or n.a.get("aria-labelledby") or n.a.get("title") or n.a.get("id") in pour
                  or n.a.get("placeholder") or any(p.tag == "label" for p in n.ancetres()))
            if not ok:
                faux("select-name" if n.tag == "select" else "label", n)
        if n.tag == "iframe" and not n.a.get("title"):
            faux("frame-title", n)
        if n.tag == "svg" and n.a.get("role") == "img" and not (
                n.a.get("aria-label") or n.a.get("aria-labelledby")
                or any(not isinstance(e, str) and e.tag == "title" for e in n.enfants)):
            faux("svg-img-alt", n)
        if focusable and any((p.tag == "a" and "href" in p.a) or p.tag == "button" or p.a.get("role") in
                             ("button", "img") for p in n.ancetres()):
            faux("nested-interactive", n)
        if n.tag == "li" and (n.parent.tag not in ("ul", "ol", "menu") or n.parent.a.get("role") not in (None, "list")):
            faux("listitem", n, f"parent <{n.parent.tag}>")
        if n.tag in ("ul", "ol") and n.a.get("role") in (None, "list"):
            for e in n.enfants:
                if not isinstance(e, str) and e.tag not in ("li", "script", "template"):
                    faux("list", n, f"enfant <{e.tag}>")
                    break
        if re.fullmatch(r"h[1-6]", n.tag):
            k = int(n.a.get("aria-level") or n.tag[1])
            h1 += k == 1
            if niveau and k > niveau + 1:
                faux("heading-order", n, f"h{niveau} puis h{k} : {n.texte()[:50]}")
            niveau = k
    if h1 == 0:
        faux("page-has-heading-one", None)
    if not any(n.tag == "title" and n.texte() for n in t.tous):
        faux("document-title", None)
    evit = [n for n in t.tous if n.tag == "a" and "evitement" in n.a.get("class", "").split()]
    if not evit or evit[0].a.get("href", "")[1:] not in ids:
        faux("bypass", None, "pas de lien d'évitement vers une cible existante")
    for i, ns in ids.items():
        if len(ns) > 1:
            faux("duplicate-id", ns[1], i)
    return erreurs


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    site = Path(args[0]) if args else RACINE / "projets/sailingmore/site"
    total, graves, exemples = Counter(), 0, {}
    tout = "--tout" in sys.argv
    for rel in (sorted(p.relative_to(site).as_posix() for p in site.rglob("*.html")) if tout else TEMOINS):
        f = site / rel
        if not f.exists():
            print(f"{rel} : ABSENTE")
            graves += 1
            continue
        err = auditer(f.read_text(encoding="utf-8"))
        c = Counter(e[0] for e in err)
        total.update(c)
        graves += sum(v for k, v in c.items() if GRAVITE[k] in ("serious", "critical"))
        if tout:
            for r, ligne, info in err:
                exemples.setdefault(r, []).append(f"{rel}:{ligne} {info}")
            continue
        print(f"{rel} : " + (", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "0"))
        if "--detail" in sys.argv:
            vus = Counter()
            for r, ligne, info in err:
                vus[r] += 1
                if vus[r] <= 4:
                    print(f"    {r} l.{ligne} {info}")
    for r, ex in exemples.items():
        print(r, *ex[:6], sep="\n    ")
    print("TOTAL :", ", ".join(f"{k} ({GRAVITE[k]}) {v}" for k, v in total.most_common()) or "0")
    print(f"serious + critical : {graves}")
    return 1 if graves else 0


if __name__ == "__main__":
    sys.exit(main())
