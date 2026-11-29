import json, re
L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']
corps = json.load(open('scripts/_niveau58_corps.json'))
RX = re.compile(r'(voraussetzung|zulassung|prerequisite|pre-requisite|requisit|pr[ée]requis|vorkenntnis|voorkennis|vereist|entry level|minimum age|suitable for|ideal for|geschikt voor|geeignet f|adatto a|indicado|dirigido a|all levels|alle niveaus|tous niveaux|for everyone|voor iedereen|jedes niveau|alle level|tutti i livelli|todos los niveles|no experience|geen ervaring|zonder ervaring|beginner|anf[äa]nger|d[ée]butant|principiant|gevorderd|advanced|erfahren|experienced|confirm[ée]|esperti)', re.I)
for i, e in enumerate(L):
    if e.get('niveau') or e.get('hors_offre'):
        continue
    t = (corps.get(e.get('lien') or '') or '')[:12000]
    seen = []; out = []
    for mm in RX.finditer(t):
        if seen and mm.start() - seen[-1] < 150:
            continue
        seen.append(mm.start())
        out.append(t[max(0, mm.start() - 50):mm.start() + 110])
        if len(out) >= 3:
            break
    print(i, (e['titre'] or '')[:35], '|', ' ## '.join(out))
