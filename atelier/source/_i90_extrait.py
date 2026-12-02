"""Tâche 90 : reconstruit `projets/sailingmore/pavillons-cours.json` à partir des pages figées de la copie
(pavillon-*.html et les trois chapitres du cours, six langues). Une seule fois : ensuite la source est le JSON.
Écrit aussi `_i90_css.txt` : les règles CSS des pavillons relevées dans la page figée."""
import html
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = RACINE / "projets" / "sailingmore" / "site"
LANGUES = ["fr", "en", "de", "it", "es", "pt"]
CHAPITRES = {"pavillons": "cours-les-pavillons-de-la-navigation", "signaux_course": "cours-les-pavillons-de-course",
             "vhf": "cours-la-vhf-usage-et-canaux"}


def lire(nom: str) -> str:
    return (SITE / nom).read_text(encoding="utf-8")


def inverse(h: str) -> str:
    """HTML d'un paragraphe -> texte balisé ({pav:id|mot}, {lexique|mot})."""
    h = re.sub(r'<a class="pav-mot" href="pavillon-([^"]+)\.html" title="[^"]*"><img [^>]*>(.*?)</a>', r"{pav:\1|\2}", h)
    h = re.sub(r'<a href="lexique\.html#([a-z0-9-]+)">(.*?)</a>', r"{\1|\2}", h)
    assert "<" not in h, h
    return html.unescape(h)


def cellule(h: str) -> str:
    assert "<" not in h, h
    return html.unescape(h)


def fiches() -> list[dict]:
    ordre = []
    suivant = "a"
    vus = set()
    while suivant and suivant not in vus:
        vus.add(suivant)
        ordre.append(suivant)
        s = lire(f"pavillon-{suivant}.html")
        nav = re.search(r'<p class="pav-nav">(.*?)</p>', s).group(1)
        liens = re.findall(r'<a href="(pavillon-[^"]+)\.html">', nav)
        suiv = [x for x in liens]
        # le lien « suivant » est le dernier, sauf pour la première fiche où il n'y en a qu'un
        suivant = suiv[-1][len("pavillon-"):] if suiv and "→" in nav else None
    out = []
    for fid in ordre:
        s = lire(f"pavillon-{fid}.html")
        h1 = re.search(r"<h1>Pavillon (.*?) \((.*?)\)</h1>", s)
        nom, code = html.unescape(h1.group(1)), html.unescape(h1.group(2))
        dl = re.search(r"<dl>(.*?)</dl>", s).group(1)
        champs = {}
        for dt, dd in re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", dl):
            champs[dt] = dd
        f = {"id": fid, "code": code, "nom": nom}
        assert html.unescape(champs.pop("Code")) == f"{code} — {nom}", (fid, champs)
        f["forme"] = html.unescape(champs.pop("Forme"))
        if "Dessin (source anglaise)" in champs:
            f["dessin"] = html.unescape(champs.pop("Dessin (source anglaise)"))
        f["sens"] = html.unescape(champs.pop("Sens dans le code"))
        if "Avec des chiffres" in champs:
            f["chiffres"] = html.unescape(champs.pop("Avec des chiffres"))
        if "En course" in champs:
            m = re.fullmatch(r'(.*?) <a class="regle" href="([^"]+)">(.*?)</a>', champs.pop("En course"))
            f["course"] = {"texte": html.unescape(m.group(1)), "href": m.group(2), "regle": html.unescape(m.group(3))}
        assert not champs, (fid, champs)
        f["en"] = html.unescape(re.search(r'<p class="pav-en"><b>In English</b> — (.*?)</p>', s).group(1))
        out.append(f)
    return out


def chapitre(cid: str, lang: str) -> dict:
    nom = CHAPITRES[cid] + ("" if lang == "fr" else f"-{lang}") + ".html"
    s = lire(nom)
    i = s.index(f'<section class="chap" id="ch')
    j = s.index('<div class="exo">', i)
    corps = s[i:j]
    d = {}
    d["t"] = html.unescape(re.search(r'<h1><span class="no">\d+</span>(.*?)</h1>', corps).group(1))
    d["p"] = [inverse(x) for x in re.findall(rf'<p id="p-{cid}-{lang}-\d+">(.*?)</p>', corps)]
    exo = s[j:s.index("</details></div>", j)]
    m = re.search(r"<h3>(.*?)</h3><p>(.*?)</p><details><summary>(.*?)</summary><p>(.*?)</p>(?:</details>)?$", exo)
    d["q"], d["a"] = inverse(m.group(2)), inverse(m.group(4))
    if cid == "pavillons":
        groupes = []
        for h3, bloc in re.findall(r'<div class="pav-groupe"><h3>(.*?)</h3><div class="pav-grille">(.*?)</div></div>', corps):
            cartes = []
            for fid, alt, titre, b, sp in re.findall(
                    r'<a class="pav-carte" href="pavillon-([^"]+)\.html"><img class="pav-img" src="pavillons/[^"]+" '
                    r'width="40" height="27" alt="([^"]*)" title="([^"]*)" loading="lazy"><b>(.*?)</b>(?:<span>(.*?)</span>)?</a>', bloc):
                assert alt == titre
                cartes.append({"id": fid, "alt": html.unescape(alt), "b": html.unescape(b), "span": html.unescape(sp) if sp else ""})
            groupes.append({"titre": html.unescape(h3), "cartes": cartes})
        d["groupes"] = groupes
        d["exo_h3"] = html.unescape(m.group(1))
    if cid == "signaux_course":
        lis = []
        sep = None
        for fid, alt, titre, nomb, reste in re.findall(
                r'<li><img class="pav-inline" src="pavillons/(.+?)\.svg" width="40" height="27" alt="(.*?)" title="(.*?)" '
                r'loading="lazy"><span><b>(.*?)</b>(.*?)</span></li>', corps):
            assert alt == titre
            mm = re.fullmatch(r'( [—–-] )(.*?) (?:<a class="regle" href="([^"]+)">(.*?)</a>|<span class="regle">(.*?)</span>)', reste)
            sep = sep or mm.group(1)
            assert sep == mm.group(1)
            lis.append({"id": fid, "alt": html.unescape(alt), "nom": html.unescape(nomb), "texte": html.unescape(mm.group(2)),
                        "href": mm.group(3) or "", "regle": html.unescape(mm.group(4) or mm.group(5))})
        d["signaux"] = lis
        d["sep"] = sep
    if cid == "vhf":
        for cls, cle, cellcls in (("vhf-canaux", "canaux", "canal"), ("vhf-appels", "appels", "appel-mot")):
            mm = re.search(rf'<div class="{cls}"><table><thead><tr><th>(.*?)</th><th>(.*?)</th></tr></thead><tbody>(.*?)</tbody></table></div>', corps)
            rows = re.findall(rf'<tr><td class="{cellcls}">(.*?)</td><td>(.*?)</td></tr>', mm.group(3))
            d[cle] = {"th": [html.unescape(mm.group(1)), html.unescape(mm.group(2))],
                      "lignes": [[cellule(a), cellule(b)] for a, b in rows]}
    return d


def main() -> None:
    donnees = {"fiches": fiches(), "langues": {}}
    for lang in LANGUES:
        donnees["langues"][lang] = {cid: chapitre(cid, lang) for cid in CHAPITRES}
    out = RACINE / "projets" / "sailingmore" / "pavillons-cours.json"
    out.write_text(json.dumps(donnees, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out, out.stat().st_size, "fiches:", len(donnees["fiches"]),
          [f["id"] for f in donnees["fiches"]][:3], "...", [f["id"] for f in donnees["fiches"]][-4:])
    # les règles CSS des pavillons, relevées dans la feuille figée du chapitre
    s = lire("cours-les-pavillons-de-course.html")
    css = max(re.findall(r"<style>(.*?)</style>", s, flags=re.S), key=len)
    regles = re.findall(r"[^{}]*\{[^{}]*\}", css)
    mes = [r.strip() for r in regles if re.search(r"\.pav-|\.vhf-|pav-signaux|pavillon", r)]
    Path(__file__).with_name("_i90_css.txt").write_text("\n".join(mes) + "\n", encoding="utf-8")
    print("css:", len(mes), "règles,", sum(map(len, mes)), "car.")


main()
