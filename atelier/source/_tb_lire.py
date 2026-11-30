"""Lecture seule (GET) de pages sources : garde le texte dans tmp_tb/ et montre les lignes utiles."""
import concurrent.futures as cf
import hashlib
import html
import re
import sys
import urllib.request
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "tmp_tb" / "pages"
D.mkdir(parents=True, exist_ok=True)
RX = re.compile(r"€|£|CHF|\bEUR\b|\bzł|participants|\bpeople\b|personnes|Personen|\bpersone\b|personas|pessoas|\bpersonen\b|\bhours?\b|heures|Stunden|\bore\b|horas|\buur\b", re.I)


def lire(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; reader)"}), timeout=20)
        b = r.read(2_000_000).decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return u, f"ERREUR {e}"
    titre = re.search(r"(?is)<title[^>]*>(.*?)</title>", b)
    t = re.sub(r"(?is)<(script|style|svg)[^>]*>.*?</\1>", " ", b)
    t = re.sub(r"(?i)<(br|/p|/div|/li|/h\d|/tr)[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    L = [" ".join(x.split()) for x in t.split("\n") if x.strip()]
    (D / (hashlib.md5(u.encode()).hexdigest()[:10] + ".txt")).write_text(u + "\n" + "\n".join(L), encoding="utf-8")
    out = [("TITRE " + html.unescape(titre.group(1).strip())[:150]) if titre else ""]
    vus = set()
    for x in L:
        if RX.search(x) and x not in vus and len(out) < MAXI:
            vus.add(x)
            out.append(x[:200])
    return u, "\n  ".join(out)


MAXI = 24
for u, s in cf.ThreadPoolExecutor(8).map(lire, sys.argv[1:]):
    print("=====", u, "\n ", s)
