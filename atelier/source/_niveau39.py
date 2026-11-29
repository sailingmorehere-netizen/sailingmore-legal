"""Passe 39 : niveau lu sur la page de l'offre (corps en cache de la passe 58).
Pose seulement si la page nomme le niveau/diplome prerequis, une seule famille de signal, et page propre a l'offre.
Usage : python3 scripts/_niveau39.py [--ecrit]"""
import json, re, sys, collections, shutil, os
P = 'projets/sailingmore/stages.json'
if '--ecrit' in sys.argv and not os.path.exists(P + '.bak-avant-39'):
    shutil.copy(P, P + '.bak-avant-39')
d = json.load(open(P, encoding='utf-8'))
L = d['offres']
corps = json.load(open('scripts/_niveau58_corps.json'))
partage = collections.Counter(e.get('lien') for e in L)
DEB = re.compile(r'complete beginners?|absolute beginners?|total beginners?|ideal for beginners|suitable for beginners|for beginners|'
                 r'no (previous |prior |sailing |boating )?experience (is )?(needed|necessary|required)|no experience\b(?! ?\?)|'
                 r'no (previous|prior) (sailing )?experience|from scratch|zero to|'
                 r'keine (segel)?vorkenntnisse|ohne (segel)?vorkenntnisse|f[üu]r anf[äa]nger|anf[äa]nger(kurs|geeignet)|einsteiger|'
                 r'voor beginners|geen (zeil)?(ervaring|voorkennis) (nodig|vereist|ben)|beginnerscursus|geschikt voor beginners|'
                 r'pour (les )?d[ée]butants?|niveau\s*:?\s*d[ée]butant|aucune exp[ée]rience|sans exp[ée]rience|ouvert [àa] tous les d[ée]butants|'
                 r'per principianti|nessuna esperienza|senza esperienza|prima esperienza in barca|corso base|'
                 r'para principiantes|sin experiencia|iniciaci[óo]n|nivel (inicial|b[áa]sico)|'
                 r'para iniciantes|sem experi[êe]ncia|n[ií]vel\s*:?\s*iniciante', re.I)
INT = re.compile(r'(day ?skipper|competent crew|coastal skipper)[^.]{0,40}(is )?(required|prerequisite|pre-requisite|needed)|'
                 r'(must|should) (have|hold|possess)[^.]{0,60}(day ?skipper|competent crew|sbf|sportbootf[üu]hrerschein|ricl|patente|icc|intermediate)|'
                 r'(prerequisite|pre-requisite|voraussetzung|pr[ée]requis)[^.]{0,30}(day ?skipper|competent crew|sbf|sportbootf[üu]hrerschein|rya)|'
                 r'fortgeschrittene anf[äa]nger|some (previous )?(sailing )?experience|gewisse (segel)?erfahrung|segelgrundlagen sind n[öo]tig|'
                 r'basiskenntnisse|enige (zeil)?ervaring|bestaande zeilervaring|intermediate level', re.I)
CON = re.compile(r'(yachtmaster|ocean|offshore)[^.]{0,40}(is )?(required|prerequisite|pre-requisite|needed|vorausgesetzt)|'
                 r'(must|should) (have|hold|possess)[^.]{0,60}(yachtmaster|coastal skipper|offshore)|'
                 r'(prerequisite|pre-requisite|voraussetzung|pr[ée]requis)[^.]{0,30}(yachtmaster|coastal skipper|offshore)|'
                 r'for (more )?(experienced|advanced) (sailors|skippers|crew|students)|(prior|previous|solid|extensive) (sailing )?experience (is )?(required|needed|necessary)|'
                 r'f[üu]r (erfahrene|fortgeschrittene)|voor (ervaren|gevorderde)|gevorderden|pour (les )?(marins )?(confirm[ée]s|exp[ée]riment[ée]s)|'
                 r'per (esperti|navigatori esperti)|para (navegantes )?(avanzados|experimentados)|erfahrene segler|advanced sailors', re.I)
ECR = '--ecrit' in sys.argv
n = collections.Counter(); rows = []
for e in L:
    if e.get('niveau') or e.get('hors_offre'):
        continue
    t = corps.get(e.get('lien') or '') or ''
    if not t or partage[e['lien']] > 1:
        n['sauté:' + ('pas de page' if not t else 'page partagée')] += 1
        continue
    t = t[:15000]
    h = {k: rx.search(t) for k, rx in (('debutant', DEB), ('intermediaire', INT), ('confirme', CON))}
    h = {k: v for k, v in h.items() if v}
    if len(h) == 1:
        k, mm = next(iter(h.items()))
        if ECR:
            e['niveau'] = k
        n[k] += 1; rows.append((k, e['titre'][:45], t[max(0, mm.start() - 40):mm.end() + 30]))
    else:
        n['ambigu' if h else 'rien'] += 1
for r in rows:
    print(*r, sep=' | ')
print(dict(n), 'reste vide', sum(1 for e in L if not e.get('niveau')))
if ECR:
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
