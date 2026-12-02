import re, html, sys, urllib.request
URLS = sys.argv[1:]
for u in URLS:
    print("==", u)
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        t = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    except Exception as e:
        print("  ERR", e); continue
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    n = 0
    for m in re.finditer(r"[^.]{0,140}(€|\$|£|price|cost|prix)[^.]{0,140}", t, flags=re.I):
        print("  ", re.sub(r"\s+", " ", m.group(0))[:260]); n += 1
        if n >= 6: break
