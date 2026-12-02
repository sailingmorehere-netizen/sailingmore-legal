#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Les trois chapitres des pavillons du cours : l'alphabet marin, les pavillons de course, la VHF.

Reconstruit le 02/12/2026 (tâche 90) : le module d'origine avait disparu et les deux relais qui le
remplaçaient s'importaient l'un l'autre. Les données sont dans `projets/sailingmore/pavillons-cours.json`,
relevées sur les pages publiées (42 fiches, six langues) — une seule source, ce module n'écrit rien en dur.

Ce que `cours_page.py` attend de lui :
    CHAPITRE_PAVILLONS   numéro du chapitre « pavillons » (posé par cours_page)
    CSS                  les règles des blocs et des fiches
    donnees()            le JSON : {"fiches": [...42], "langues": {fr: {pavillons, signaux_course, vhf}}}
    poser_textes(TEXTES) range titre, paragraphes et exercice des trois chapitres dans TEXTES[langue]["ch"]
    baliser(s)           {pav:id|mot} -> repère qui survit à l'échappement HTML
    rendre(s)            repère -> lien vers la fiche, avec la vignette du pavillon
    bloc(id, lang)       le HTML propre au chapitre (grille, liste des signaux, tableaux VHF)
    ecrire_pages(d, css) une page `pavillon-<id>.html` par pavillon (français, noindex), SVG recopiés si absents
"""
from __future__ import annotations

import html as _html
import json
import os
import shutil
from pathlib import Path

RACINE = Path(os.environ.get("SITE_ROOT", str(Path(__file__).resolve().parent.parent)))
DONNEES = RACINE / "projets" / "sailingmore" / "pavillons-cours.json"
SITE = RACINE / "projets" / "sailingmore" / "site"
CHAPITRES = ("pavillons", "signaux_course", "vhf")
CHAPITRE_PAVILLONS = 13  # écrasé par cours_page : rang du chapitre « pavillons » dans CHAPITRES

CSS = """
.pav-inline{vertical-align:-6px;margin:0 .12em;border:1px solid #c9c9c9;border-radius:4px}
.pav-mot{text-decoration:none;white-space:nowrap}
.pav-mot img{border:1px solid #c9c9c9;border-radius:4px;vertical-align:-6px;margin-right:.25em}
.pav-grille-tout{margin:1.2em 0}
.pav-groupe h3{margin:1.2em 0 .4em;font-size:1em;letter-spacing:.04em;text-transform:uppercase;color:#555}
.pav-grille{display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:.5em}
.pav-carte{display:flex;flex-direction:column;align-items:center;gap:.15em;padding:.35em .2em;
  border:1px solid #e2e2e2;border-radius:4px;text-decoration:none;color:inherit;background:#fbfbfb}
.pav-carte:hover{border-color:#0a5;background:#f2fbf6}
.pav-carte img{width:100%;height:auto;max-height:56px;object-fit:contain}
.pav-carte b{font-size:.85em;color:#10161f}
.pav-carte span{font-size:.7em;color:#666;text-align:center;line-height:1.1}
.pav-signaux ul{list-style:none;padding:0;margin:1em 0}
.pav-signaux li{display:flex;gap:.6em;align-items:flex-start;margin:.6em 0}
.pav-signaux img{flex:0 0 40px;border:1px solid #c9c9c9;border-radius:4px}
.vhf-canaux table{border-collapse:collapse;margin:1em 0;font-size:.95em}
.vhf-canaux th,.vhf-canaux td{border-bottom:1px solid #e2e2e2;padding:.35em .8em .35em 0;text-align:left}
.vhf-canaux .canal{font-weight:700;white-space:nowrap}
.vhf-appels table{border-collapse:collapse;margin:1em 0;font-size:.92em}
.vhf-appels th,.vhf-appels td{border-bottom:1px solid #e2e2e2;padding:.5em .8em .5em 0;text-align:left;vertical-align:top}
.vhf-appels .appel-mot{font-weight:700;text-transform:uppercase;letter-spacing:.03em;white-space:nowrap}
.pav-inline{height:1em;width:auto}
.pav-fiche{display:flex;flex-wrap:wrap;gap:1.6em;align-items:flex-start;margin:1.2em 0}
.pav-fiche dl{margin:0;flex:1 1 22em;min-width:0;max-width:34em}
.pav-fiche dt{font-size:.75em;text-transform:uppercase;letter-spacing:.05em;color:#666;margin-top:.7em;font-weight:600}
.pav-fiche dd{margin:.1em 0 0}
.pav-grande{border:1px solid #c9c9c9;border-radius:4px;max-width:100%;height:auto}
.pav-en{font-size:.9em;color:#444;border-top:1px solid #e2e2e2;padding-top:.8em;margin-top:1.6em}
.pav-nav{margin:1.8em 0;font-size:.95em}
.pav-nav a{color:inherit;opacity:.85}
.pav-nav a:hover{opacity:1}
"""

_D: dict | None = None
_DEB, _FIN = "", ""  # repères privés : ni l'échappement HTML ni le balisage lexique n'y touchent


def donnees() -> dict:
    """Le JSON des pavillons, lu une fois."""
    global _D
    if _D is None:
        _D = json.loads(DONNEES.read_text(encoding="utf-8"))
        _D["_par_id"] = {f["id"]: f for f in _D["fiches"]}
    return _D


def _fiche(fid: str) -> dict:
    f = donnees()["_par_id"].get(fid)
    if f is None:
        raise KeyError(f"pavillon inconnu : {fid}")
    return f


def _e(s: str) -> str:
    return _html.escape(s, quote=False)


def _a(s: str) -> str:
    return _html.escape(s, quote=True)


def poser_textes(TEXTES: dict) -> None:
    """Range les trois chapitres dans les langues que `cours_page` sert (celles qui sont à la fois dans
    TEXTES et dans les données) : titre, paragraphes, exercice. Les blocs viennent de `bloc()`."""
    for lang, t in TEXTES.items():
        chap = donnees()["langues"].get(lang)
        if not chap:
            continue
        for cid in CHAPITRES:
            c = chap[cid]
            t["ch"][cid] = {"t": c["t"], "p": list(c["p"]), "q": c["q"], "a": c["a"]}


def baliser(s: str) -> str:
    """`{pav:id|mot}` (ou `{pav:id}`) devient un repère qui traverse `html.escape` et le balisage lexique."""
    out, i = [], 0
    while True:
        j = s.find("{pav:", i)
        if j < 0:
            out.append(s[i:])
            return "".join(out)
        k = s.find("}", j)
        if k < 0:
            out.append(s[i:])
            return "".join(out)
        corps = s[j + 5:k]
        fid, _, mot = corps.partition("|")
        out.append(s[i:j])
        out.append(f"{_DEB}{fid}|{mot or _fiche(fid)['code']}{_FIN}")
        i = k + 1


def _vignette(f: dict, classe: str) -> str:
    nom = _a(f"Pavillon {f['nom']}")
    return (f'<img class="{classe}" src="pavillons/{f["id"]}.svg" width="40" height="27" alt="{nom}" '
            f'title="{nom}" loading="lazy">')


def rendre(s: str) -> str:
    """Remplace les repères posés par `baliser` (le mot est déjà échappé) par le lien vers la fiche."""
    while _DEB in s:
        i = s.index(_DEB)
        j = s.index(_FIN, i)
        fid, _, mot = s[i + 1:j].partition("|")
        f = _fiche(fid)
        lien = (f'<a class="pav-mot" href="pavillon-{fid}.html" title="{_a("Pavillon " + f["nom"])}">'
                f'{_vignette(f, "pav-inline")}{mot}</a>')
        s = s[:i] + lien + s[j + 1:]
    return s


def _regle(href: str, texte: str) -> str:
    if href:
        return f'<a class="regle" href="{_a(href)}">{_e(texte)}</a>'
    return f'<span class="regle">{_e(texte)}</span>'


def _grille(c: dict) -> str:
    groupes = []
    for g in c["groupes"]:
        cartes = []
        for k in g["cartes"]:
            nom = _a(k["alt"])
            sp = f"<span>{_e(k['span'])}</span>" if k["span"] else ""
            cartes.append(f'<a class="pav-carte" href="pavillon-{k["id"]}.html"><img class="pav-img" '
                          f'src="pavillons/{k["id"]}.svg" width="40" height="27" alt="{nom}" title="{nom}" '
                          f'loading="lazy"><b>{_e(k["b"])}</b>{sp}</a>')
        groupes.append(f'<div class="pav-groupe"><h3>{_e(g["titre"])}</h3><div class="pav-grille">{"".join(cartes)}</div></div>')
    return f'<div class="pav-grille-tout">{"".join(groupes)}</div>'


def _signaux(c: dict) -> str:
    lis = []
    for x in c["signaux"]:
        nom = _a(x["alt"])
        lis.append(f'<li><img class="pav-inline" src="pavillons/{x["id"]}.svg" width="40" height="27" alt="{nom}" '
                   f'title="{nom}" loading="lazy"><span><b>{_e(x["nom"])}</b>{c["sep"]}{_e(x["texte"])} '
                   f'{_regle(x["href"], x["regle"])}</span></li>')
    return f'<div class="pav-signaux"><ul>{"".join(lis)}</ul></div>'


def _tableau(classe: str, t: dict, classe_cellule: str) -> str:
    tete = "".join(f"<th>{_e(h)}</th>" for h in t["th"])
    lignes = "".join(f'<tr><td class="{classe_cellule}">{_e(a)}</td><td>{_e(b)}</td></tr>' for a, b in t["lignes"])
    return f'<div class="{classe}"><table><thead><tr>{tete}</tr></thead><tbody>{lignes}</tbody></table></div>'


def bloc(cid: str, lang: str) -> str:
    """Le HTML propre au chapitre `cid`, dans la langue `lang` (français si la langue manque)."""
    langues = donnees()["langues"]
    c = (langues.get(lang) or langues["fr"])[cid]
    if cid == "pavillons":
        return _grille(c)
    if cid == "signaux_course":
        return _signaux(c)
    if cid == "vhf":
        return _tableau("vhf-canaux", c["canaux"], "canal") + _tableau("vhf-appels", c["appels"], "appel-mot")
    return ""


def _page(f: dict, prec: dict | None, suiv: dict | None, css: str, entete: str) -> str:
    fid, nom, code = f["id"], f["nom"], f["code"]
    titre = f"Pavillon {nom} ({code})"
    lignes = [("Code", _e(f"{code} — {nom}")), ("Forme", _e(f["forme"]))]
    if f.get("dessin"):
        lignes.append(("Dessin (source anglaise)", _e(f["dessin"])))
    lignes.append(("Sens dans le code", _e(f["sens"])))
    if f.get("chiffres"):
        lignes.append(("Avec des chiffres", _e(f["chiffres"])))
    if f.get("course"):
        k = f["course"]
        lignes.append(("En course", f'{_e(k["texte"])} {_regle(k["href"], k["regle"])}'))
    dl = "".join(f"<dt>{dt}</dt><dd>{dd}</dd>" for dt, dd in lignes)
    nav = []
    if prec:
        nav.append(f'<a href="pavillon-{prec["id"]}.html">← {_e(prec["nom"])}</a>')
    nav.append(f'<a href="cours.html#ch{CHAPITRE_PAVILLONS}-fr">Tous les pavillons</a>')
    if suiv:
        nav.append(f'<a href="pavillon-{suiv["id"]}.html">{_e(suiv["nom"])} →</a>')
    desc = f"Le pavillon {nom} ({code}) du Code international de signaux : forme, couleurs, sens et usage en course."
    return (f'<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{_e(titre)} — Sailing More</title>'
            f'<link rel="canonical" href="https://sailingmore.fr/pavillon-{fid}.html">'
            f'<meta name="description" content="{_a(desc)}"><meta name="robots" content="noindex,follow">'
            f'<style>{css}</style></head><body>\n{entete}<div class="page">\n'
            f'<h1>{_e(titre)}</h1><div class="pav-fiche"><img class="pav-grande" src="pavillons/{fid}.svg" '
            f'width="240" height="160" alt="{_a("Pavillon " + nom)}"><dl>{dl}</dl></div>'
            f'<p class="pav-en"><b>In English</b> — {_e(f["en"])}</p>'
            f'<p class="pav-nav">{" · ".join(nav)}</p></div>\n</body></html>\n')


def ecrire_pages(dossier: Path, css: str) -> list[str]:
    """Écrit les 42 pages `pavillon-<id>.html` dans `dossier` ; recopie les SVG s'ils n'y sont pas déjà."""
    import site_blocks  # noqa: PLC0415  (la barre du site : un seul endroit)
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    fiches = donnees()["fiches"]
    entete = site_blocks.entete_site("cours.html", ["fr"])
    ecrites = []
    for i, f in enumerate(fiches):
        page = _page(f, fiches[i - 1] if i else None, fiches[i + 1] if i + 1 < len(fiches) else None, css, entete)
        (dossier / f"pavillon-{f['id']}.html").write_text(page, encoding="utf-8")
        ecrites.append(f"pavillon-{f['id']}.html")
    src, dst = SITE / "pavillons", dossier / "pavillons"
    if src.is_dir() and src.resolve() != dst.resolve():
        dst.mkdir(parents=True, exist_ok=True)
        for svg in src.glob("*.svg"):
            if not (dst / svg.name).exists():
                shutil.copyfile(svg, dst / svg.name)
    return ecrites


if __name__ == "__main__":
    d = donnees()
    print(f"{len(d['fiches'])} pavillons · langues : {', '.join(d['langues'])}")
