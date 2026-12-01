import re, sys, html, urllib.request
for u in sys.argv[1:]:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf8', 'replace')
    except Exception as x:
        print('ERR', u, x); continue
    h = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
    print('==', u, len(t))
    pat = r'(?:2026|2027)'
    seen = 0
    for m in re.finditer(pat, t):
        print('  ...', t[max(0, m.start()-70):m.end()+50])
        seen += 1
        if seen >= 8: break
