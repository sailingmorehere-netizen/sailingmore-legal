"""GET seul : pages iSail, guide Happy Sailing, Slowlife, Schnuppern, Vaarbewijs."""
import re, html, urllib.request, json
for u in ['https://www.zeilschoolisail.nl/jeugdzeilkamp', 'https://www.zeilschoolisail.nl/zeilles-kinderen',
          'https://www.zeilschoolisail.nl/jeugdzeilkamp/zonder-overnachting', 'https://www.zeilschoolisail.nl/jeugdzeilkamp/boten',
          'https://www.zeilschoolisail.nl/jeugdzeilkamp/de-ark', 'https://www.zeilschoolisail.nl/volwassenen/nwd-kajuitcursus', 'HAPPY']:
    if u == 'HAPPY':
        u = next(o['lien'] for o in json.load(open('/opt/data/cache/claude-nuit/travail/projets/sailingmore/stages.json'))['offres']
                 if o['titre'].startswith('Which Sailing Course'))
    try:
        t = urllib.request.urlopen(u, timeout=20).read().decode('utf-8', 'ignore')
    except Exception as e:
        print(u, e)
        continue
    h = re.findall(r'(?s)<(?:title|h1)[^>]*>(.*?)</(?:title|h1)>', t)
    t = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', t)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    print('##', u, len(t), [re.sub(r'<[^>]+>', '', x).strip()[:90] for x in h][:3])
    for m in list(re.finditer(r'€\s?\d+|\$\s?\d+|\d+\s?euro', t))[:8]:
        print('    ', t[max(0, m.start() - 90):m.end() + 40])
