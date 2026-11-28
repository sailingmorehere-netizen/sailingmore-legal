import re, subprocess, html
U = ['https://solentsail.com/', 'https://solentsail.com/prices/', 'https://ecoledecroisiereslowlife.com/', 'https://ecoledecroisiereslowlife.com/tarifs',
     'https://ecoledecroisiereslowlife.com/stage-voile-hauturier', 'https://ventdularge.org/', 'https://www.compagniadellavela.org/', 'https://www.compagniadellavela.org/tariffe/',
     'https://segelschule-insel-reichenau.de/kurse/grundkurs/', 'https://segelschule-grosse-freiheit.de/kurse/kinder/', 'https://www.rcmarsc.es/escuela-de-vela']
for url in U:
    t = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', url], capture_output=True).stdout.decode('utf-8', 'replace')
    links = re.findall(r'href="([^"]*(?:prix|tarif|price|preis|prezz|rates|cost)[^"]*)"', t, re.I)
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t)); t = re.sub(r'\s+', ' ', t)
    hits = [t[max(0, m.start()-50):m.end()+15] for m in re.finditer(r'\d[\d.,\']*\s*(?:€|£|EUR|GBP|euros?|,-)|[€£]\s*\d', t)][:4]
    print('##', url, len(t), sorted(set(links))[:4])
    for h in hits: print('   ', h)
