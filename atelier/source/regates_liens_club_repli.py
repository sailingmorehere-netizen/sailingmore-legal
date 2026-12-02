# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Lien de repli des régates manage2sail sans lien : la page du CLUB sur manage2sail (vraie URL, lue sur
manage2sail, jamais fabriquée). L'identifiant d'un club est lu sur la page d'un de ses événements déjà liés
(lien « Club/Detail/<id> » dont le texte == nom du club) ; sinon pris dans CLUBS_VERIFIES (identifiants
trouvés par recherche puis vérifiés : le titre de la page == nom du club). Lecture seule sur le réseau."""
import json, re, sys, time, html as H, shutil, urllib.request, collections
B = 'projets/sailingmore/'
UA = {'User-Agent': 'Mozilla/5.0'}
CLUBS_VERIFIES = {
    'Kalevi Jahtklubi': 'baa422ba-dcf4-4efa-9db0-92106dc64cd2',
    'Circolo Velico Lago di Lugano': '1288b170-0168-4b37-84eb-1e187bbc45a9',
    'Seglerkameradschaft Scheppen e.V.': '4eca2718-9308-48de-a2c6-81de62956894',
    'Saaremaa Merispordi Selts': '13b5615c-6f15-4de5-9dad-e9f180053738',
}


def lit(u):
    for n in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode('utf-8', 'ignore')
        except Exception:
            time.sleep(2 * (n + 1))
    return ''


d = json.load(open(B + 'regates.json', encoding='utf-8'))
L = d['regates']
sans = [e for e in L if not e.get('lien') and e.get('club')]
clubs = {e['club'] for e in sans}
ids = dict(CLUBS_VERIFIES)
exemple = {}
for e in L:
    if e.get('club') in clubs and 'manage2sail.com' in (e.get('lien') or '') and '/event/' in e['lien']:
        exemple.setdefault(e['club'], e['lien'])
for c, u in sorted(exemple.items()):
    if c in ids:
        continue
    h = lit(u)
    for i, t in re.findall(r'href="/[A-Za-z-]+/Club/Detail/([0-9a-f-]{36})"[^>]*>([^<]*)', h):
        if H.unescape(t).strip() == c:
            ids[c] = i
            break
print('clubs sans lien', len(clubs), 'identifies', len(ids), flush=True)
shutil.copyfile(B + 'regates.json', B + 'regates.json.bak-avant-76')
n = 0
for e in sans:
    i = ids.get(e['club'])
    if i:
        e['lien'] = 'https://www.manage2sail.com/en-US/Club/Detail/' + i
        e['lien_repli'] = 'club'
        n += 1
json.dump(d, open(B + 'regates.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('remplis', n)
