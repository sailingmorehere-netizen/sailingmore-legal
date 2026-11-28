import os, re, subprocess, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(R, 'tmp_prix_d')
U = {'rcmar': 'https://www.rcmarsc.es/cursos-vela-infantil-verano-2026/tarifas',
     'rehbach': 'https://segelschule-rehbach.de/preise/',
     'reichenau': 'https://segelschule-insel-reichenau.de/preise/',
     'schluchsee': 'https://segelschule-schluchsee.de/preise/',
     'scuola': 'https://www.scuolavela.com/it/tariffe/corsi-di-vela/',
     'ueberlingen': 'https://segelschule-ueberlingen.de/ausbildung/preise/',
     'windzone': 'https://www.windzone.es/inicio/tarifas/'}
for k, url in U.items():
    t = subprocess.run(['curl', '-sL', '--max-time', '25', '-A', 'Mozilla/5.0', url], capture_output=True).stdout.decode('utf-8', 'replace')
    t = re.sub(r'(?s)<(script|style).*?</\1>', ' ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t)); t = re.sub(r'\s+', ' ', t)
    open(os.path.join(D, 'T_' + k + '.txt'), 'w').write(t)
    print('##', k, len(t))
    n = 0
    for m in re.finditer(r'\d[\d.,\']*\s*(?:€|EUR|Euro|CHF|,-)|(?:€|EUR|CHF)\s*\d', t):
        print('  ', t[max(0, m.start()-70):m.end()+15]); n += 1
        if n >= 14: break
