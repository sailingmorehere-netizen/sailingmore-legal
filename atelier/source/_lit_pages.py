import re, sys, urllib.request, html
for u in sys.argv[1:]:
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read(300000).decode('utf-8', 'ignore')
    except Exception as x:
        print(u, 'ERR', x); continue
    b = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', b, flags=re.S)
    t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', b)))
    print('==', u, len(t))
    for m in re.finditer(r'(?i)(based (in|at)|located|depart\w*|starting (from|in)|embark\w*|marina|Hamble|Southampton|Lefkas|Split|Florida|Tortola|BVI|Annapolis|Key West|Virgin Islands|Ionian|Athens|Turkey|Marmaris|Fethiye|Gocek|Kos|Heeg|Willemstad|Den Oever|Lelystad|Medemblik|Harlingen|Scheveningen|IJmuiden)', t):
        pass
    seen = set()
    for m in re.finditer(r'(?i)(based (in|at)|located (in|at)|depart\w* from|start\w* (from|in)|embark\w* (in|at|from)|Hamble|Southampton|Lefkas|Split\b|Florida|Tortola|Annapolis|Key West|Marmaris|Fethiye|Gocek|Heeg|Willemstad|Medemblik|Harlingen|Scheveningen|IJmuiden|Lelystad|Vouliagmeni|Alimos|Preveza|Kos\b|Corfu|Zadar|Trogir|Biograd)', t):
        s = t[max(0, m.start() - 70):m.end() + 70]
        k = m.group(0).lower()
        if k in seen: continue
        seen.add(k); print('  ..', s)
        if len(seen) > 7: break
