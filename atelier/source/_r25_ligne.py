import re, urllib.request, urllib.error
def lire(u):
    try:
        with urllib.request.urlopen(u, timeout=30) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, ''
    except Exception as e:
        return str(e), ''
B = 'https://sailingmore.fr/'
for n in ('sitemap.xml', 'sitemap-ports.xml', 'ports/', 'dates-modif.json', 'ecole-7seas.html', 'chant-cheer-ly-men.html'):
    c, t = lire(B + n)
    print(n, c, 'urls', t.count('<url>'), re.findall(r'<title>[^<]*</title>', t)[:1], re.findall(r'"dateModified"\s*:\s*"[^"]*"', t)[:1])
