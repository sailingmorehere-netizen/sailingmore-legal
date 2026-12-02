"""Tâche 41 : texte complet (GET seul) des pages d'offres encore affichées et sans lieu."""
import html, json, re, subprocess

L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
for i in (121, 122, 609):
    c = subprocess.run(['curl', '-sL', '-m', '25', '-A', 'Mozilla/5.0', L[i]['lien']],
                       capture_output=True, text=True, errors='replace').stdout
    for m in re.findall(r'(?is)<meta[^>]+(?:description|og:title)[^>]+>', c):
        print(html.unescape(m))
    t = re.sub(r'(?is)<(script|style|svg|noscript|head)\b.*?</\1>', ' ', c)
    t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)))
    print(f'\n### {i} {L[i]["titre"]}\n{t[:5000]}')
print('--- autres offres des mêmes écoles, avec lieu')
for o in L:
    if o['ecole_slug'] in ('lowlife', 'ventdularge') and o.get('lieu'):
        print(o['ecole_slug'], '|', o['titre'], '|', o['lieu'], '|', o['lien'])
