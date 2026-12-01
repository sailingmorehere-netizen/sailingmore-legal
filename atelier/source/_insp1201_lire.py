"""GET seulement : titre, H1, H2/H3 des pages candidates (indices passés en argument)."""
import json, re, sys, html, urllib.request
from concurrent.futures import ThreadPoolExecutor
d = json.load(open('projets/sailingmore/stages.json'))
I = [int(a) for a in sys.argv[1:]]

def lire(i):
    u = d['offres'][i]['lien']
    try:
        r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        return urllib.request.urlopen(r, timeout=20).read().decode('utf-8', 'ignore')
    except Exception as e:
        return 'ERREUR %s' % e

def net(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s)).split())

with ThreadPoolExecutor(10) as ex:
    for i, p in zip(I, ex.map(lire, I)):
        o = d['offres'][i]
        print('\n##', i, o['ecole'], '|', o['titre'][:60])
        if p.startswith('ERREUR'):
            print(p[:100]); continue
        p = re.sub(r'(?s)<(script|style|nav|footer)\b.*?</\1>', ' ', p)
        t = re.search(r'(?s)<title[^>]*>(.*?)</title>', p)
        print('T:', net(t.group(1))[:90] if t else '')
        H = [(m.group(1), net(m.group(2))[:55]) for m in re.finditer(r'(?s)<h([123])\b[^>]*>(.*?)</h\1>', p)]
        print('H:', ' / '.join(f'{a}:{b}' for a, b in H if b)[:600])
        txt = net(p)
        print('prix:', re.findall(r'(?:[€£]\s?\d[\d.,]*|\d[\d.,]*\s?(?:€|EUR\b))', txt)[:8], len(txt))
