#!/usr/bin/env python3
"""Diagnostic des filtres de regles-de-course (lecture seule)."""
import json, collections, re
from pathlib import Path
d = json.load(open(Path(__file__).resolve().parent / "regles.json"))
regs = d["regles"]
print("n", len(regs))
print("parties declarees:", json.dumps(d.get("parties"), ensure_ascii=False)[:900] if not isinstance(d.get("parties"), int) else d["parties"])
ct = collections.Counter()
for x in regs:
    for t in x["themes"]:
        ct[(x["partie"], t)] += 1
print("croisement partie x theme:")
for (p, t), n in sorted(ct.items()):
    print(" ", p, t, n)
par_theme = collections.defaultdict(set)
for x in regs:
    par_theme[x["partie"]] |= set(x["themes"])
print("parties->themes:", {k: sorted(v) for k, v in par_theme.items()})
# themes multiples
print("doubles:", [(x["num"], x["themes"]) for x in regs if len(x["themes"]) > 1])
# longueur resume fr, exemples
L = [len(x["resume"]["fr"].split()) for x in regs]
print("mots resume fr min/moy/max", min(L), sum(L)//len(L), max(L))
ex = collections.Counter(len(x["exemples"]) if isinstance(x["exemples"], list) else -1 for x in regs)
print("nb exemples:", sorted(ex.items()))
e0 = next(x for x in regs if x["exemples"])
print(json.dumps(e0["exemples"][0], ensure_ascii=False)[:600])
print("sanction non vide:", sum(1 for x in regs if x["sanction"]))
print("avec section:", collections.Counter((x["partie"], x["section"]) for x in regs if x["section"]).most_common(30))
print("num 1er:", [x["num"] for x in regs][:20], "...")
