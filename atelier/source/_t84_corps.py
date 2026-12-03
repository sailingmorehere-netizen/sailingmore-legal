import re
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[1] / "projets/sailingmore/site"


def corps(nom):
    t = (S / nom).read_text(encoding="utf-8")
    print("=================", nom)
    if "--css" in sys.argv:
        print((re.findall(r"<style\b[^>]*>.*?</style>", t, re.S) or [""])[0][:2500])
    b = t[t.find("<body"):]
    b = re.sub(r"<!--(mer|entete|avis|cr)-debut-->.*?<!--\1-fin-->", r"[\1]", b, flags=re.S)
    b = re.sub(r'<header class="entete">.*?</header>', "[HEADER]", b, flags=re.S)
    b = re.sub(r'<div class="mer-fond mer-fond-commandes">.*?</div>\s*</div>', "[CMD]", b, flags=re.S)
    b = re.sub(r"(<script\b[^>]*>)(.{160}).*?</script>", r"\1\2…</script>", b, flags=re.S)
    b = re.sub(r"<svg\b.*?</svg>", "<svg/>", b, flags=re.S)
    print(b[:int(sys.argv[1])])
    print("--- fin:", b[-700:])


for n in sys.argv[2].split(","):
    corps(n)
