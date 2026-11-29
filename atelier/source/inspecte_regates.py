import json, collections
d = json.load(open('projets/sailingmore/regates.json', encoding='utf-8'))
L = d['regates']
print(collections.Counter(e['niveau'] for e in L).most_common(20))
print(collections.Counter(tuple(e['sources']) for e in L).most_common(10))
print(collections.Counter(e['type'] for e in L).most_common(10))
for e in L:
    if e['niveau']:
        print(json.dumps(e, ensure_ascii=False)[:400]); break
print(collections.Counter(bool(e['connue']) for e in L))
