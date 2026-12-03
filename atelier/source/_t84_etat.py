import re
from verifie_peau_d5 import fichiers, ANCIENNES, FILIGRANE

for f in fichiers('divers'):
    t = open(f, encoding='utf-8').read()
    low = t.lower()
    print("==", f.split('site/')[1], len(t))
    print(" html:", re.findall(r'<html[^>]*>', t)[:1], "| body:", re.findall(r'<body[^>]*>', t)[:1])
    print(" couleurs:", {c: low.count(c) for c in ANCIENNES if c in low}, "filigrane:", t.count(FILIGRANE))
    print(" style:", [len(x) for x in re.findall(r'<style\b.*?</style>', t, re.S)], "css:", re.findall(r'<link[^>]+stylesheet[^>]*>', t))
    print(" header:", re.findall(r'<(?:header|nav|footer)\b[^>]*>', t)[:6])
    print(" scripts:", len(re.findall(r'<script\b', t)), "marques:", sorted(set(re.findall(r'<!--[a-z-]+-debut-->', t))), "noindex:", 'noindex' in t, "canvas:", '<canvas' in t, "iframe:", '<iframe' in t, "styleattr:", len(re.findall(r'style="', t)))
    cls = sorted({c for a in re.findall(r'class="([^"]+)"', re.sub(r'<script\b.*?</script>|<svg\b.*?</svg>', '', t, flags=re.S)) for c in a.split()})
    print(" classes:", " ".join(cls)[:900])
