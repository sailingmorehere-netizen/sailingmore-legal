import re, subprocess, html
C = [
 ('https://seafarersailing.co.uk/rya-training-centres/yachtmaster-scheme/competent-crew/', 'Lefkas|Hamble|Southampton|based in|depart'),
 ('https://seafarersailing.co.uk/rya-training-centres/yachtmaster-scheme/day-skipper-shorebased/', 'Lefkas|Hamble|Southampton|online|classroom'),
 ('https://sailingvirgins.com/sailing/beginner', 'Tortola|Virgin Islands|Annapolis|Florida'),
 ('https://tiptopsailing.nl/zeilvakanties/', 'Lefkas|Willemstad|Griekenland'),
 ('https://www.neilson.co.uk/sailing', 'Paleros|Lefkas|Vassiliki|Greece'),
 ('https://www.neilson.co.uk/beach/activities/dinghy-sailing-holidays', 'Paleros|Vassiliki|Greece'),
 ('https://alturavela.it/noleggio/noleggio-barca-a-vela/', 'Sardegna|Roma|Porto|partenza'),
 ('https://www.debird.nl/zeilschool/zeilschoolvloot/', 'Medemblik|Lelystad|Loosdrecht|Friesland|haven'),
 ('https://ecoledecroisiereslowlife.com/stage-de-voile-sur-mesure-voilier-habitable-apprendre-la-voile', 'Bretagne|port|base'),
]
for u, mot in C:
    r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', u], capture_output=True, text=True).stdout
    t = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r, flags=re.S))
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))
    print('==', u, len(r), len(t))
    if len(t) < 200: print(r[:200])
    for m in list(re.finditer(mot, t, re.I))[:4]:
        print('   ...', t[max(0, m.start()-100):m.end()+100])
