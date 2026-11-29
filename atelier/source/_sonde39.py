import json, re, collections
P = 'projets/sailingmore/stages.json'
L = json.load(open(P, encoding='utf-8'))['offres']
corps = json.load(open('scripts/_niveau58_corps.json'))
m = [e for e in L if not e.get('niveau') and not e.get('hors_offre')]
print(len(m), 'avec corps', sum(1 for e in m if corps.get(e.get('lien'))))
RX = re.compile(r'.{60}(beginner|no experience|no previous|no prior|prerequisite|pre-requisite|must (have|hold)|required|d[ée]butant|anf[äa]nger|vorkenntnisse|voorkennis|esperienza|experiencia|principiant|pr[ée]requis|exp[ée]rience|niveau|level|ervaring|zeilervaring).{80}', re.I)
c = collections.Counter(); ex = {}
for e in m:
    t = corps.get(e.get('lien')) or ''
    for mm in RX.finditer(t):
        k = mm.group(1).lower(); c[k] += 1; ex.setdefault(k, []).append((e['titre'][:40], mm.group(0)))
print(c.most_common())
import random; random.seed(1)
for k in ('no experience', 'prerequisite', 'must have', 'required', 'level', 'beginner', 'vorkenntnisse', 'ervaring', 'esperienza', 'experiencia', 'expérience'):
    for t, s in random.sample(ex.get(k, []), min(3, len(ex.get(k, [])))):
        print(k, '|', t, '|', s)
