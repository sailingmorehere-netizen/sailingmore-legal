import re
from pathlib import Path

S = Path(__file__).resolve().parents[1] / "projets/sailingmore/site"
for n in ("delete.html", "404.html", "mon-compte.html", "apercu-schemas.html", "qui-sommes-nous.html"):
    t = (S / n).read_text(encoding="utf-8")
    print("=================", n)
    h = re.search(r'<header class="entete">.*?</header>', t, re.S)
    if n == "delete.html":
        print(re.sub(r"<svg\b.*?</svg>", "<svg/>", h[0], flags=re.S)[:2500])
        a = re.search(r"<!--avis-debut-->.*?<!--avis-fin-->", t, re.S)
        print("AVIS", a[0][:1500], "| pos header", h.start(), "avis", a.start(), "entete-marq", t.find("<!--entete-debut-->"), t.find("<!--entete-fin-->"))
    for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", t, re.S):
        print("  S", m[1][:80], "|", " ".join(m[2].split())[:110], "@", "head" if m.start() < t.find("<body") else "body")
    head = t[:t.find("<body")]
    print(" HEAD:", re.sub(r"<(style|script)\b.*?</\1>", r"<\1/>", head, flags=re.S)[:1800])
    if n == "apercu-schemas.html":
        b = t[t.find("<!--entete-fin-->"):]
        b = re.sub(r"<!--(mer)-debut-->.*?<!--\1-fin-->", "", b, flags=re.S)
        b = re.sub(r"<svg\b.*?</svg>", "<svg/>", b, flags=re.S)
        print(" BODY", b[:2500])
