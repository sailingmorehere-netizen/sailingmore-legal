#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Niveau des offres de stages lu dans la page `lien` — seulement si la page le dit (tâche 64).

Règle : ne pas deviner. Une offre sans niveau (hors `hors_offre`) voit sa page lue (GET, lecture seule) ;
le niveau n'est posé que si une formule explicite de la liste ci-dessous y figure, et qu'aucune formule
d'un autre niveau n'y figure. Pages moteur/radio/secourisme/STCW : laissées vides (pas d'échelle de voile).

    python3 scripts/stages_niveaux_pages.py            # affiche ce qui serait posé
    python3 scripts/stages_niveaux_pages.py --ecrire   # écrit dans projets/sailingmore/stages.json
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
STAGES = RACINE / "projets/sailingmore/stages.json"
_I = re.IGNORECASE

HORS = re.compile(r"powerboat|motor|\bSRC\b|\bUBI\b|\bVHF\b|first aid|STCW|\bPPR\b|diesel|engine|outboard|"
                  r"kayak|caiac|windsurf|waterski|apnea|\bFKN\b|\bBLSD\b|workboat|\bSBF\b|marifon|funk|"
                  r"binnenvaart|vaarbewijs|stability|security|engineering|leadership|cadetship|careers", _I)

PHRASES = {
    "debutant": re.compile(
        r"no (prior |previous |sailing )?(sailing )?experience (is )?(required|necessary|needed)|"
        r"no experience (is )?(required|necessary|needed)|(suitable|ideal|perfect|designed) for (complete )?beginners|"
        r"for (complete )?beginners|keine (segel)?vorkenntnisse|ohne vorkenntnisse|f[üu]r anf[äa]nger|"
        r"geen (zeil)?ervaring (nodig|vereist)|voor beginners|sin experiencia (previa )?(necesaria|requerida)?|"
        r"no se requiere experiencia|per principianti|pour d[ée]butants?", _I),
    "tous_niveaux": re.compile(
        r"all levels|all abilities|alle niveaus|alle niveaus|alle (leistungs|erfahrungs)stufen|alle niveaus|"
        r"jedes (k[öo]nnens)?niveau|todos los niveles|tutti i livelli|tous niveaux|"
        r"beginners (and|to) (experienced|advanced)|f[üu]r anf[äa]nger und fortgeschrittene", _I),
    "intermediaire": re.compile(
        r"intermediate (sailors|level|skills)|gevorderden|f[üu]r fortgeschrittene|"
        r"nivel intermedio|livello intermedio", _I),
    "confirme": re.compile(
        r"experienced sailors only|previous (sailing )?experience (is )?(required|essential)|"
        r"prior (sailing )?experience (is )?(required|essential)|advanced sailors|"
        r"nur f[üu]r erfahrene|experiencia previa (necesaria|requerida)", _I),
}


def texte(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (lecture)"})
        h = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    except Exception:
        return ""
    h = re.sub(r"(?is)<(script|style|nav|footer|header)\b.*?</\1>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", h)


def lire_niveau(o: dict) -> tuple[str, str]:
    t = o.get("titre", "")
    if HORS.search(t) or HORS.search(o.get("lien", "")):
        return "", ""
    page = texte(o["lien"])
    trouves = {k: m.group(0) for k, p in PHRASES.items() if (m := p.search(page))}
    if len(trouves) == 1:
        k, ph = next(iter(trouves.items()))
        return k, ph
    return "", ""


def main() -> int:
    d = json.loads(STAGES.read_text(encoding="utf-8"))
    cibles = [o for o in d["offres"] if not o.get("niveau") and not o.get("hors_offre")]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lire_niveau, cibles))
    n = 0
    for o, (nv, ph) in zip(cibles, res):
        if nv:
            n += 1
            print(f"{nv:13} {o['titre'][:50]:50} « {ph} »")
            if "--ecrire" in sys.argv:
                o["niveau"] = nv
                o["niveau_src"] = "page"
    print(f"{n} niveaux lus sur {len(cibles)} offres vides")
    if "--ecrire" in sys.argv and n:
        STAGES.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
