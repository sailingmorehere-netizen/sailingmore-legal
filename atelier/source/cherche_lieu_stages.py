import json, re, subprocess, html
d = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))
L = d if isinstance(d, list) else d['offres']
MOTS = r"(Annapolis|Florida|Key West|Tortola|BVI|Caribbean|Solent|Gosport|Hamble|Portsmouth|Southampton|Plymouth|Cherbourg|Marseille|Bretagne|Lorient|Brest|Toulon|Hyères|La Rochelle|Pornichet|Port Camargue|Lugrin|Leukerbad|Lelystad|Medemblik|Sint Annaland|Greece|Athens|Lefkas|Croatia|Split|Cowes|Brighton|Mallorca|Palma|Genova|Roma|Napoli|Sicilia|Sardegna)"
out = {}
for i, o in enumerate(L):
    if o.get('lieu') in (None, '', 0):
        try:
            t = subprocess.run(['curl', '-sL', '--max-time', '20', o['lien']], capture_output=True, text=True).stdout
        except Exception as e:
            t = ''
        t = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S))
        t = re.sub(r'<[^>]+>', ' ', t)
        t = re.sub(r'\s+', ' ', t)
        ms = re.findall(MOTS, t)
        from collections import Counter
        out[i] = (o['titre'], len(t), Counter(ms).most_common(4))
        print(i, o['titre'][:40], len(t), Counter(ms).most_common(4), flush=True)
