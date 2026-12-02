import json, re, html, sys, urllib.request
l = json.load(open('projets/sailingmore/stages.json'))['offres']
for i in [47, 70, 79, 146, 159, 160, 174, 241, 255, 292, 356, 455, 456, 458, 597, 619, 890, 953, 967, 971, 976, 203]:
    h = urllib.request.urlopen(urllib.request.Request(l[i]['lien'], headers={'User-Agent': 'Mozilla/5.0 (lecture)'}), timeout=20).read().decode('utf-8', 'replace')
    h = re.sub(r'(?is)<(script|style|nav|footer|header|select|noscript)\b.*?</\1>', ' ', h)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'(?s)<[^>]+>', ' ', h)))
    mot = {47: 'Aimed at', 70: 'Required experience', 146: 'tutti i livelli', 356: 'families are', 455: 'Solent Yacht Day Sailing Experience', 456: 'Experience Builders', 597: "Who it's for", 890: 'C+S', 967: 'co dalej', 971: 'Kappseglingskurs', 976: 'Vi forventer', 241: 'Pre Course', 255: 'Commercial Endorsement'}.get(i)
    p = t.rfind(mot) if mot and i in (455, 456, 597) else (t.find(mot) if mot else -1)
    if i in (455, 456):
        k = [m.start() for m in re.finditer(r'(?i)suitable|no experience|all levels|beginner|who is', t)]
        p = k[0] if k else p
    p = max(0, p - 300) if p >= 0 else 0
    print(f"\n### {i} {l[i]['titre'][:70]}\n{t[p:p + 1100]}")
