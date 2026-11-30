#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""cours_pl.py — pages polonaises EN PRÉPARATION du cours : sommaire + 18 leçons (30/11/2026).

Dérivées des pages -pt (même structure, mêmes schémas), textes dans cours_pl_textes/*.txt (« index|texte polonais »,
index = rang de la chaîne dans cours_pl_textes/source.json). Le polonais N'EST PAS ouvert : pages en noindex,
hors sitemap, absentes du sélecteur, aucun hreflang d'une autre langue vers elles.
Habillage réduit et entièrement polonais : la barre, le menu et les scripts communs ne parlent pas polonais.
Une chaîne sans traduction (texte du -pt modifié) : la page n'est PAS réécrite, et elle est signalée.
Appelé à la fin de decoupe_cours.py, puis d'accueil_site.py (après les passes qui habillent tous les *.html).
"""
import html
import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
SITE = ICI.parent / "projets" / "sailingmore" / "site"
TEXTES = ICI / "cours_pl_textes"
BASE = "https://sailingmore.fr/"
HORS = re.compile(r"cours-(kite|wingfoil|paddle|planche|pumpfoil|la-meteo-(cotiere|de-regate|du-large|du-lac))-")
ATTRS = r'(\s(?:alt|title|aria-label|placeholder)=")([^"]*)(")'

# Identiques en polonais : sigles, mots de procédure radio, alphabet international, titres officiels anglais.
IDENTIQUES = re.compile(
    r"(COLREG|RRS) [\d. a-z)]+|sailing\.org|mayday|pan pan|securite|AP|Alfa|Bravo|Charlie|Delta|Echo|Foxtrot|Golf|"
    r"Hotel|India|Juliett|Kilo|Lima|Mike|November|Oscar|Papa|Quebec|Romeo|Sierra|Tango|Uniform|Victor|Whiskey|"
    r"X-ray|Yankee|Zulu|Zero|One|Two|Three|Four|Five|Six|Seven|Eight|Niner|noir|Look-out|Risk of Collision|"
    r"Sailing Vessels Underway and Vessels Under Oars|"
    r"Action to Avoid Collision|Sailing Vessels|Overtaking|Head-on Situation|Crossing Situation|"
    r"Action by (Give-way|Stand-on) Vessel|Responsibilities Between Vessels")
# Les -pt portent ces titres de règles en allemand : le polonais cite le titre officiel anglais.
TITRES_RRS = {
    "Starten von Wettfahrten": "Starting Races", "Rückrufe": "Recalls", "Startstrafen": "Starting Penalties",
    "Den Kurs segeln": "Sailing the Course", "Eine Tonne berühren": "Touching a Mark",
    "Auf entgegengesetztem Bug": "On Opposite Tacks", "Auf demselben Bug, überlappend": "On the Same Tack, Overlapped",
    "Auf demselben Bug, nicht überlappend": "On the Same Tack, Not Overlapped", "Beim Wenden": "While Tacking",
    "Kontakt vermeiden": "Avoiding Contact", "Wegerecht erwerben": "Acquiring Right of Way",
    "Kursänderung": "Changing Course", "Auf demselben Bug; Raumkurs": "On the Same Tack; Proper Course",
    "Raum an der Tonne": "Mark-Room", "Raum zum Passieren eines Hindernisses": "Room to Pass an Obstruction",
    "Raum zum Wenden an einem Hindernis": "Room to Tack at an Obstruction",
    "Strafen zum Zeitpunkt des Vorfalls": "Penalties at the Time of an Incident", "Faires Segeln": "Fair Sailing",
    "Sicherheit": "Safety"}
# Petits nœuds d'un seul mot portugais, entre deux balises.
PETITS = {"(90°), o": "(90°),", ", o": ",", ". A": ". "}
AVIS = ("Polska wersja kursu jest w przygotowaniu. Rozdziały o pogodzie na poszczególnych akwenach i o innych sportach "
        "wodnych, pozostałe działy serwisu oraz symulator pierwszeństwa nie są jeszcze dostępne po polsku.")


def pages_pt():
    return sorted(p for p in SITE.glob("cours*-pt.html") if not HORS.match(p.name))


def nom_pl(nom_pt):
    return nom_pt[:-len("-pt.html")] + "-pl.html"


def traductions():
    source = json.loads((TEXTES / "source.json").read_text(encoding="utf-8"))
    tr = {}
    for f in sorted(TEXTES.glob("*.txt")):
        for ligne in f.read_text(encoding="utf-8").splitlines():
            if ligne.strip():
                i, texte = ligne.split("|", 1)
                tr[source[int(i)]] = texte
    for s in source:
        if s in TITRES_RRS:
            tr[s] = TITRES_RRS[s]
        elif s not in tr and IDENTIQUES.fullmatch(s):
            tr[s] = s
    return tr


def segment(t):
    a = t.index('<div data-l="pt">')
    n = 0
    for m in re.finditer(r"<(/?)div\b[^>]*>", t[a:]):
        n += -1 if m.group(1) else 1
        if not n:
            return t[a:a + m.end()]
    raise ValueError("segment -pt non fermé")


def traduire(seg, tr, noms, manque):
    seg = re.sub(r'<section class="exo-sim".*?</section>', "", seg, flags=re.S)   # simulateur : texte en JS, pas de pl
    seg = re.sub(r"<(script|style\b[^>]*data-pt)\b.*?</(script|style)>", "", seg, flags=re.S)

    def un(v):
        net = html.unescape(v).strip()
        if net in PETITS:
            neuf = PETITS[net]
        elif not re.search(r"[^\W\d_]{2}", net):
            return v
        elif net in tr:
            neuf = tr[net]
        else:
            manque.add(net)
            return v
        avant = v[:len(v) - len(v.lstrip())]
        apres = v[len(v.rstrip()):]
        # une espace entre le texte et la balise voisine ; la ponctuation reste collée
        if neuf[:1] in ",.;:)":
            avant = ""
        return avant + html.escape(neuf, quote=True) + apres

    morceaux = re.split(r"(<style\b.*?</style>|<[^>]*>)", seg, flags=re.S)
    for k, tok in enumerate(morceaux):
        if k % 2:
            if not tok.startswith("<style"):
                morceaux[k] = re.sub(ATTRS, lambda m: m.group(1) + un(m.group(2)) + m.group(3), tok)
        else:
            morceaux[k] = un(tok)
    seg = "".join(morceaux).replace('<div data-l="pt">', '<div data-l="pl">', 1)

    # liens : une leçon polonaise, une ancre de la page ou la source externe ; tout le reste (pages sans polonais) est délié
    def lien(m):
        attrs, dedans = m.group(1), m.group(2)
        h = re.search(r'\shref="([^"]*)"', attrs)
        if not h:
            return m.group(0)
        cible, _, ancre = h.group(1).partition("#")
        if cible in noms:
            neuf = nom_pl(cible) + ("#" + ancre if ancre else "")
        elif not cible or cible.startswith("https://sailing.org/"):
            neuf = h.group(1)
        else:
            cl = re.search(r'\sclass="[^"]*"', attrs)
            return "<span%s>%s</span>" % (cl.group(0) if cl else "", dedans)
        return "<a%s>%s</a>" % (attrs.replace(h.group(0), ' href="%s"' % neuf), dedans)

    seg = re.sub(r"<a\b([^>]*)>(.*?)</a>", lien, seg, flags=re.S)
    # ids et ancres suffixés de la langue
    return re.sub(r'((?:\bid="|href="[^"]*#|aria-labelledby="|url\(#)[^")]*?)-pt(?=[-")])', r"\1-pl", seg)


def court(s, n=155):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def page(t, nom, corps):
    e = lambda x: html.escape(x, quote=True)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", corps, re.S)
    titre = re.sub(r"\s+", " ", html.unescape(re.sub(r'<span class="no">.*?</span>|<[^>]+>', "", h1.group(1)))).strip()
    if nom != "cours-pl.html":
        titre += " — Teoretyczny kurs żeglarski"
    titre += " | Sailing More"
    p1 = re.search(r"<p\b[^>]*>(.*?)</p>", corps, re.S)
    desc = court(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p1.group(1)))).strip())
    tete = t[:t.index("</head>")]
    styles = "".join(m for m in re.findall(r"<style\b[^>]*>.*?</style>", tete, re.S))
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": titre, "description": desc,
          "inLanguage": "pl", "url": BASE + nom}
    return ('<!doctype html>\n<!-- © 2026 Sailing More — tous droits réservés. All rights reserved. -->\n'
            '<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex"><title>%s</title><meta name="description" content="%s">'
            '<link rel="canonical" href="%s%s"><link rel="alternate" hreflang="pl" href="%s%s">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:locale" content="pl_PL"><meta property="og:url" content="%s%s">'
            '<script type="application/ld+json">%s</script>%s'
            '<style>.pl-barre{display:flex;gap:1rem;justify-content:space-between;flex-wrap:wrap;padding:.8rem 1rem}'
            '.pl-barre a{color:inherit}.pl-avis{margin:0;padding:.6rem 1rem;background:#0e2338;color:#e8eef4;font-size:.9rem}'
            '</style></head>\n<body><nav class="pl-barre" aria-label="Nawigacja kursu"><a href="/">Sailing More</a>'
            '<a href="cours-pl.html">Spis treści kursu</a></nav>'
            '<p class="pl-avis" role="note">Strona w budowie — podgląd, nie udostępniać. %s</p>\n'
            '<div class="page">\n%s\n</div>\n<footer class="pl-barre">© 2026 Sailing More — sailingmore.fr</footer>\n'
            '</body></html>\n') % (e(titre), e(desc), BASE, nom, BASE, nom, e(titre), e(desc), BASE, nom,
                                   json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c"), styles, e(AVIS), corps)


def ecrire_pages():
    tr = traductions()
    sources = pages_pt()
    noms = {p.name for p in sources}
    ecrites, manques = [], {}
    for p in sources:
        t = p.read_text(encoding="utf-8")
        manque = set()
        corps = traduire(segment(t), tr, noms, manque)
        if manque:
            manques[p.name] = sorted(manque)
            continue
        nom = nom_pl(p.name)
        (SITE / nom).write_text(page(t, nom, corps), encoding="utf-8")
        ecrites.append(nom)
    for nom, m in manques.items():
        print("polonais : %s non écrite, %d chaîne(s) sans traduction : %s" % (nom, len(m), m[:3]))
    return ecrites


if __name__ == "__main__":
    n = ecrire_pages()
    print("pages polonaises écrites :", len(n))
    raise SystemExit(0 if len(n) == len(pages_pt()) else 1)
