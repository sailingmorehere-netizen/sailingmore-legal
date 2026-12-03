"""État de la famille ports avant bascule (lecture seule) : variantes de gabarit."""
import collections, re, glob, os, sys
S = "projets/sailingmore/site"
fs = sorted(glob.glob(S + "/ports/*.html")) + [S + "/ports.html"]
c = collections.Counter()
ex = {}
for f in fs:
    t = open(f, encoding="utf-8").read()
    cles = []
    for nom, motif in (("d5", 'data-peau="d5"'), ("css2", "/ports/fiches.css?v=2"), ("css", "/ports/fiches.css"),
                       ("leaflet", "unpkg.com/leaflet"), ("google", "maps.googleapis"), ("plangue", "ports-langues.js"),
                       ("style", "<style"), ("cartehaut", 'class="carte-haut"'), ("noindex", "noindex"),
                       ("avis", "avis-construction"), ("entete", 'class="entete"'), ("refresh", 'http-equiv="refresh"'),
                       ("filigrane", "École de voile en ligne"), ("e23", "e23a3e"), ("0f2", "0f2a3c"), ("0f24", "0f2438"), ("0b1d", "0b1d2a"),
                       ("mer", "mer-fond"), ("equilibre", 'id="equilibre"'), ("cr", "<!--cr-debut-->")):
        if motif in t or motif in t.lower():
            cles.append(nom)
    k = tuple(cles)
    c[k] += 1
    ex.setdefault(k, []).append(os.path.relpath(f, S))
print(len(fs))
for k, n in c.most_common(15):
    print(n, k, ex[k][:3])
