import json, re
L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
corps = json.load(open('scripts/_niveau39_corps.json'))
old = json.load(open('scripts/_niveau58_corps.json'))
RX = re.compile(r'(prerequisite|pre-requisite|entry requirement|requirements?:|who (is it|should)|who this|suitable for|suited to|ideal for|aimed at|designed for|for (those|anyone|students|individuals)|all levels|no experience|no prior|beginner|novice|experienced|advanced|intermediate|livello|principiant|esperien|principianti|ervaring|niveau|d[ée]butant|no previous|age \d+|minimum age|holders? of|must (have|hold|be)|you (will )?need)', re.I)
for i, e in enumerate(L):
    if e.get('niveau') or e.get('hors_offre'):
        continue
    u = e.get('lien') or ''
    if len(old.get(u) or '') >= 1500 or not corps.get(u):
        continue
    t = corps[u][:9000]
    seen = []; out = []
    for mm in RX.finditer(t):
        if seen and mm.start() - seen[-1] < 200:
            continue
        seen.append(mm.start()); out.append(t[max(0, mm.start() - 40):mm.start() + 130])
        if len(out) >= 3:
            break
    print(i, (e['titre'] or '')[:32], '|', ' ## '.join(out))
