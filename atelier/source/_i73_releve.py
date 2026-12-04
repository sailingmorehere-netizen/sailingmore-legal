import json, re, html, urllib.request, concurrent.futures as cf
o = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
ecoles = ('Seafarer Sailing', 'Segelschule Rückenwind', 'Segelschule Weber', 'Soleil Scuola Nautica', 'Urban Truant', 'Lagoo Segelschule Zürich', 'Seven Seas School of Yachting', 'Zeilschool iSail')
c = [(i, x) for i, x in enumerate(o) if x['ecole'] in ecoles and not x.get('duree_jours') and not x.get('hors_offre') and not x.get('info')]
RX = re.compile(r'(?i)(\b(\d{1,2}|one|two|three|four|five|ein|zwei|drei|vier|fünf|due|tre|quattro|cinque)[ -]*(-?day|days?\b|Tage?\b|tägig\w*|giorni|giornat\w|dagen|weekends?\b|Wochenenden?|Wochen\b|weeks?\b|settiman\w)|\bDauer\b|\bDuration\b|\bDurata\b|Wochenendkurs|Tageskurs)')
def lire(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; reader)'}), timeout=20)
        s = r.read().decode(r.headers.get_content_charset() or 'utf-8', 'replace')
    except Exception as e:
        return 'ERR %s' % e
    s = re.sub(r'(?is)<(script|style|nav|header|footer)\b.*?</\1>', ' ', s)
    s = re.sub(r'(?i)</(p|div|li|h\d|tr|td)>|<br\s*/?>', '\n', s)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return '\n'.join(re.sub(r'\s+', ' ', l).strip() for l in s.split('\n') if l.strip())
urls = sorted({x['lien'] for _, x in c})
with cf.ThreadPoolExecutor(8) as p:
    pages = dict(zip(urls, p.map(lire, urls)))
partage = {u: sum(x['lien'] == u for x in o) for u in urls}
for i, x in c:
    t = pages[x['lien']]
    print('##', i, '|', x['titre'], '|', x.get('debut'), '|', x['lien'], '| partage', partage[x['lien']])
    if t.startswith('ERR'):
        print('  ', t[:80]); continue
    n = 0
    for l in t.split('\n'):
        m = RX.search(l)
        if m:
            print('   -', l[max(0, m.start()-80):m.end()+90]); n += 1
            if n == 5: break
