"""Tâche 84 : habille les 21 pages en vérifiant, page par page, que le texte lu n'a pas changé."""
import difflib
import re
from html.parser import HTMLParser

import peau_d5_divers as D
import tete_page

HORS = {"script", "style", "svg", "header", "footer", "title"}


class Lu(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hors, self.mots, self.liens = 0, [], []

    def handle_starttag(self, t, a):
        if t in HORS:
            self.hors += 1
        elif not self.hors and t == "a":
            self.liens.append(dict(a).get("href"))

    def handle_endtag(self, t):
        if t in HORS:
            self.hors -= 1

    def handle_data(self, d):
        if not self.hors:
            self.mots += d.split()


def lire(h):
    h = D._COPY.sub("", D._sans_commandes(D._MER.sub("", h)))
    p = Lu()
    p.feed(h[h.find("<body"):])
    return p.mots, p.liens


def tete(h):
    h = h[:h.find("</head>")]
    return re.findall(r"<title>.*?</title>|<meta (?!name=\"(?:theme-color|sm-peau))[^>]*>|<link[^>]*>", h)


site = tete_page.SITE
for f in sorted({f for m in D.MOTIFS for f in site.glob(m)}):
    nom = f.relative_to(site).as_posix()
    avant = f.read_text(encoding="utf-8")
    apres = D.habiller(avant, nom)
    (m1, l1), (m2, l2) = lire(avant), lire(apres)
    if "http-equiv=\"refresh\"" in avant:
        m2 = m2[:-4]
    diff = [x for x in difflib.ndiff(m1, m2) if x[0] in "+-"]
    f.write_text(apres, encoding="utf-8")
    print(f"{nom:28s} {len(avant):6d} -> {len(apres):6d} | mots {len(m1)}/{len(m2)} diff:{' '.join(diff)[:200] or 'aucune'}"
          f" | liens perdus:{sorted(set(map(str, l1)) - set(map(str, l2)))} | tête identique:{tete(avant) == tete(apres)}"
          f" | idempotent:{D.habiller(apres, nom) == apres}"
          f" | div:{len(re.findall(r'<div\b', D._SCRIPT.sub('', apres)))}/{D._SCRIPT.sub('', apres).count('</div>')}"
          f" | barre:{apres.count('class=\"entete\"')} avis:{avant.count('<!--avis-debut-->')}/{apres.count('<!--avis-debut-->')}")
