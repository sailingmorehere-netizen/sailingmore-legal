# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Tâche 17 : lit la page `lien` des offres sans prix_eur (GET seul) et écrit les extraits contenant un
montant (toutes devises) dans cache/p17/releve.json. Ne modifie pas stages.json."""
import json, re, html, os, urllib.request, concurrent.futures as cf
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
cand = [(i, e) for i, e in enumerate(d['offres']) if e.get('prix_eur') in (None, '', 0) and e.get('lien')]
N = r'\d(?:[\d.,   ]{0,8}\d)?'
CUR = r'(?:€|£|\$|CHF|EUR|GBP|USD|HUF|RON|Ft\b|lei\b|euros?\b|Fr\.)'
PAT = re.compile(rf'(?:{CUR}\s?{N}|{N}(?:,-|\.-|,–)?\s?{CUR})', re.I)


def lire(x):
    i, e = x
    try:
        r = urllib.request.Request(e['lien'], headers={'User-Agent': 'Mozilla/5.0 (lecture)'})
        rep = urllib.request.urlopen(r, timeout=25)
        t = rep.read(1500000).decode('utf-8', 'replace')
        final = rep.geturl()
    except Exception as ex:
        return i, {'err': str(ex)[:80]}
    t = re.sub(r'(?is)<(script|style|noscript|svg)\b.*?</\1>', ' ', t)
    t = re.sub(r'(?is)<!--.*?-->', ' ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = re.sub(r'\s+', ' ', t)
    m = list(PAT.finditer(t))
    return i, {'final': final, 'n': len(m), 'len': len(t),
               'ex': [t[max(0, a.start() - 90):a.end() + 40] for a in m[:10]], 'texte': t[:40000]}


os.makedirs('cache/p17', exist_ok=True)
with cf.ThreadPoolExecutor(8) as ex:
    R = dict(ex.map(lire, cand))
res = {str(i): {'ecole': d['offres'][i]['ecole_slug'], 'titre': d['offres'][i]['titre'], 'lien': d['offres'][i]['lien'],
                'hors': bool(d['offres'][i].get('hors_offre')), 'devise': d['offres'][i].get('devise'), **v}
       for i, v in R.items()}
json.dump(res, open('cache/p17/releve.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(res), 'pages ;', sum(1 for v in res.values() if v.get('ex')), 'avec montant ;',
      sum(1 for v in res.values() if v.get('err')), 'en erreur ;', sum(v['hors'] for v in res.values()), 'hors_offre')
