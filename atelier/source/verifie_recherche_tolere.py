#!/usr/bin/env python3
"""Copie locale de /opt/data/scripts/verifie_recherche_tolere.py (même table de cas, mêmes tests).
Seuls changent les chemins : le site et le scratch sont ceux de la copie de travail.
Usage : python3 scripts/verifie_recherche_tolere.py  — code 0 = objectif atteint.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = RACINE / "projets" / "sailingmore" / "site"
JS = SITE / "recherche-tolere.js"

PAGES = {
    "chants-de-marin.html": "chants",
    "lexique.html": "lexique",
    "ports.html": "ports",
    "references.html": "références",
    "regates.html": "régates",
    "regles-apercu.html": "règles (aperçu)",
    "regles-de-course.html": "règles de course",
    "stages.html": "stages",
}

CAS = [
    ("regate", "Régate — départ et parcours", True),
    ("regatte", "Régate — départ et parcours", True),
    ("RÉGATE", "regate cotière", True),
    ("lexiqe", "Lexique du marin", True),
    ("Marseile", "Port de Marseille", True),
    ("regle 10", "Règle 10 — abordage", True),
    ("optimist", "Stage Optimist à Rolle", True),
    ("voile", "Moteur hors-bord", False),
    ("zzz", "Lexique du marin", False),
]

NODE = r"""
const fs = require('fs');
const src = fs.readFileSync(process.argv[1], 'utf8');
const sandbox = {window: {}, globalThis: {}};
sandbox.window.SM_tolere = undefined;
let fn = null;
try {
  const f = new Function('window', 'globalThis', src + "\n;return (typeof SM_tolere==='function')?SM_tolere:(window&&window.SM_tolere);");
  fn = f(sandbox.window, sandbox.globalThis);
} catch (e) { console.log(JSON.stringify({erreur: 'chargement: ' + e.message})); process.exit(0); }
if (typeof fn !== 'function') { console.log(JSON.stringify({erreur: 'SM_tolere introuvable'})); process.exit(0); }
const cas = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = cas.map(([q, t]) => { try { return !!fn(t, q); } catch (e) { return 'err:' + e.message; } });
console.log(JSON.stringify({resultats: out}));
"""


def main() -> int:
    manques: list[str] = []
    if not JS.exists():
        manques.append("site/recherche-tolere.js absent")
    else:
        tmp = RACINE / "tmp_n52_cas-recherche.json"
        tmp.write_text(json.dumps([[q, t] for q, t, _ in CAS], ensure_ascii=False), encoding="utf-8")
        p = subprocess.run(["node", "-e", NODE, str(JS), str(tmp)],
                           capture_output=True, text=True, timeout=60)
        try:
            res = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            res = {"erreur": (p.stderr or p.stdout or "node muet").strip()[:200]}
        if "erreur" in res:
            manques.append("node : " + res["erreur"])
        else:
            rates = [f"« {q} » vs « {t[:28]} » → {r} au lieu de {att}"
                     for (q, t, att), r in zip(CAS, res["resultats"]) if r is not att]
            if rates:
                manques.append(f"{len(rates)} cas ratés : " + "; ".join(rates[:4]))

    sans = []
    for nom, libelle in PAGES.items():
        f = SITE / nom
        if not f.exists():
            sans.append(f"{libelle} (page absente)")
            continue
        h = f.read_text(encoding="utf-8", errors="ignore")
        if "recherche-tolere.js" not in h:
            sans.append(f"{libelle} (ne charge pas le fichier)")
        elif "SM_tolere(" not in h:
            sans.append(f"{libelle} (ne s'en sert pas dans son filtre)")
    if sans:
        manques.append(f"{len(sans)} page(s) sans tolérance : " + ", ".join(sans))

    if manques:
        print("recherche : objectif NON atteint")
        for m in manques:
            print(" -", m)
        return 1
    print(f"recherche : objectif atteint — {len(PAGES)} pages tolèrent les fautes, {len(CAS)} cas passés")
    return 0


if __name__ == "__main__":
    sys.exit(main())
