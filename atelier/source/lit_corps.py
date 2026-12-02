import re, subprocess, html, json
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else d['offres']
for o in L:
    if o.get('ecole_slug') == 'seafarer' and o.get('lieu'):
        print('SEAF', o['lieu'], o['titre'], o['lien'])
def txt(u):
    r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', u], capture_output=True, text=True).stdout
    t = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r, flags=re.S))
    return r, re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))
for u, k in [('https://seafarersailing.co.uk/rya-training-centres/yachtmaster-scheme/competent-crew/', 'Competent Crew'),
             ('https://seafarersailing.co.uk/rya-training-centres/yachtmaster-scheme/day-skipper-practical/', 'Day Skipper Practical'),
             ('https://seafarersailing.co.uk/rya-training-centres/icc/', 'ICC'),
             ('https://ventdularge.org/formation-voilier/stage-formation-equipier-pont-voilier/', ''),
             ('https://ecoledecroisiereslowlife.com/renseignements-croisiere-habitable', 'Bretagne')]:
    r, t = txt(u)
    print('==', u, len(r), len(t))
    ms = [m.start() for m in re.finditer(k, t)] if k else [0]
    i = ms[2] if len(ms) > 2 else (ms[-1] if ms else 0)
    print(t[i:i+900] if k != 'Bretagne' else t[:600])
