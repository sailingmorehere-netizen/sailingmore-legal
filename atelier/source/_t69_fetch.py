import json, subprocess, os, re, sys
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = max((x for x in d.values() if isinstance(x, list)), key=len)
v = lambda x: x in (None, '', [])
ECOLES = {'solentboat', 'uksa', 'tiptop', 'sailway', 'grossefreiheit', 'oltremare', '7seas'}
os.makedirs('/tmp/t69', exist_ok=True)
MOIS = r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|janv|févr|mars|avr|mai|juin|juil|août|sept|déc|jan|mrt|mei|okt|gen|mag|giu|lug|ago|set|ott|dic|ene|abr|dez|mär|märz|okt)[a-zé]*\.?'
pat = re.compile(r'(\b\d{1,2}(st|nd|rd|th)?\s+(of\s+)?' + MOIS + r'\s+20\d\d|\b20\d\d-\d\d-\d\d|\b\d{1,2}[./]\d{1,2}[./]20\d\d)', re.I)
for i, e in enumerate(L):
    if e.get('ecole_slug') in ECOLES and v(e.get('debut')):
        f = f'/tmp/t69/{i}.html'
        if not os.path.exists(f):
            subprocess.run(['curl', '-sL', '-m', '20', '-A', 'Mozilla/5.0', '-o', f, e['lien']])
        try:
            t = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            t = ''
        t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
        t = re.sub(r'<[^>]+>', ' ', t)
        m = [x[0] for x in pat.findall(t)]
        print(i, e['ecole_slug'], len(t), m[:6])
