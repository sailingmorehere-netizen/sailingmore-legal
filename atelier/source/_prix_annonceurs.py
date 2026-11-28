import re, sys
t = open('projets/sailingmore/site/annonceurs.html', encoding='utf-8').read()
print(len(t), t.count('\n'))
for m in re.finditer(r'[^<>]{0,80}\d[\d   ]*\s?€[^<>]{0,80}', t):
    print(m.start(), m.group(0).strip()[:200])
for m in re.finditer(r'(?i)grille|v6|tarif', t):
    print('K', m.start(), t[max(0, m.start()-60):m.start()+100].replace('\n', ' '))
