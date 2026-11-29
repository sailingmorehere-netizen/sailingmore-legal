import re, sys, html, urllib.request
for u in sys.argv[1:]:
    print('=====', u)
    try:
        r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        t = urllib.request.urlopen(r, timeout=20).read().decode('utf8', 'ignore')
    except Exception as x:
        print('ERR', x); continue
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', t)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    for k in list(re.finditer(r'\b(2026|2027)\b|\d{1,2}\.\s?\d{1,2}\.\s?(\d{2,4})?', t))[:12]:
        print('  ', t[max(0, k.start() - 60):k.end() + 60])
