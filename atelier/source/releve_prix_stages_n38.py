#!/usr/bin/env python3
"""Tâche 38 : lit (lecture seule) les 9 pages lien sans prix et montre les passages avec un montant."""
import re, sys, urllib.request, html

URLS = [
    "https://www.compagniadellavela.org/open-day-scuola-vela-2-giugno/",
    "https://segelschule-grosse-freiheit.de/kurse/termine/",
    "https://segelschule-insel-reichenau.de/kurse/motorbootscheine/bodenseeschifferpatent-kat-a-motor/",
    "https://segelschule-insel-reichenau.de/kurse/segelschein/bodenseeschifferpatent-kat-d-segel/",
    "https://segelschule-insel-reichenau.de/kurse/grundkurs/",
    "https://segelschule-insel-reichenau.de/kurse/motorbootscheine/hochrheinpatent/",
    "https://tiptopsailing.nl/zeilvakanties/flottielje-zeilen/flottielje-zeilen-lefkas/",
    "https://tiptopsailing.nl/flottielje-zeilen-corfu/",
    "https://tiptopsailing.nl/zeilvakanties/lefkas-meezeilen/",
]
for u in URLS:
    print("=====", u)
    try:
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode("utf-8", "replace")
    except Exception as e:
        print("ERREUR", e)
        continue
    raw = re.sub(r"(?s)<(script|style).*?</\1>", " ", raw)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    n = 0
    for m in re.finditer(r"(€|EUR|Euro)", t):
        print("  ..." + t[max(0, m.start() - 110): m.end() + 90])
        n += 1
        if n >= 8:
            break
    if not n:
        print("  (aucun montant en euros dans le HTML)")
