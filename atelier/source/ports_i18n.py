#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""ports_i18n.py — la couche de langue des ports et des stories (tâche 42).

Seul écrivain de la couche : sélecteur (data-lang), hreflang, textes, js/ports-langues.js et les
alternates des sitemaps. Même principe que les fiches bateaux : une seule adresse par page, la langue
par `?lang=xx` ; aucune page n'est créée ni supprimée.

  python3 scripts/ports_i18n.py                 pose (ou repose) la couche sur toute la copie
  python3 scripts/ports_i18n.py --voir ports/x.html it     texte affiché d'une page dans une langue

Le texte d'une page = les chaînes communes (js/ports-langues.js, tirées de ports_i18n_textes.py) + un
bloc propre à la page (titre et chapô des fiches). Hors du français, la notice rédigée est remplacée
par un chapô composé à partir des données de la fiche, et les textes libres d'OpenStreetMap qu'on ne
sait pas traduire (Description…) sont masqués : jamais de français sous une étiquette étrangère.
`controle()` est la lecture de contrôle, appelée par verifie_langue.py.
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import peau_d5_ports  # noqa: E402
import ports_i18n_textes as TX  # noqa: E402
import site_blocks  # noqa: E402

SITE = ICI.parent / "projets" / "sailingmore" / "site"
LG = TX.LG
TOUTES = ["fr"] + LG
URL = "https://sailingmore.fr"
DICO = {**TX.FIXES, **TX.PAYS, **TX.DIRECTIONS}
MOTIFS = [(re.compile(m), s) for m, s in TX.MOTIFS]
NEUTRES = {"OpenStreetMap", "OpenSeaMap", "EMODnet", "EMODnet Human Activities", "Google Maps", "Sailing More", "Instagram",
           "Facebook", "NM", "VHF", "Sailing", "More", "© 2026 Sailing More", "5 NM", "10 NM", "20 NM", "40 NM", "80 NM", "© 2026 Sailing More — sailingmore.fr", "⟵"}
# lignes de tableau dont la valeur est un nom propre ou une coordonnée de contact : reprise telle quelle
LIGNES_NOMS = {"Commune", "Adresse", "Code postal", "Exploitant", "Téléphone", "Courriel", "Site web"}
HEURES = re.compile(r"^(?:24/7|(?:Mo|Tu|We|Th|Fr|Sa|Su|PH|SH|off|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|sunrise|sunset|[0-9]|[ ,;:+\-/\[\]])+)$")
MESURE = r"^[\d.,]+ ?(?:m|A)?$"


def echappe(t: str) -> str:
    return html.escape(t, quote=True)


def propre(t: str) -> str:
    return " ".join(t.split())


# ---------- traduction d'une chaîne (miroir exact de tr() en JavaScript) ----------
def _date(texte, i):
    m = re.match(r"^(\d+) (\S+) (\d{4})$", texte)
    if not m or m.group(2).lower() not in TX.MOIS_FR:
        return None
    l = LG[i]
    return TX.DATE[l].format(n=int(m.group(1)), m=TX.MOIS[l][TX.MOIS_FR.index(m.group(2).lower())], a=m.group(3))


def tr(s: str, lang: str):
    """La chaîne dans la langue, ou None si on ne sait pas la traduire."""
    i = LG.index(lang)
    if s in DICO:
        return DICO[s][i]
    for motif, sorties in MOTIFS:
        m = motif.match(s)
        if not m:
            continue
        rate = []

        def rend(x):
            if x.group(2) is not None:                       # {?2 texte} : seulement si le groupe 2 existe
                return " " + x.group(3) if m.group(int(x.group(2))) else ""
            op, g = x.group(4), m.group(int(x.group(5)))
            if op == "":
                v = g
            elif op == "t":
                v = tr(g, lang)
            elif op == "d":
                v = g.replace(",", ".") if lang == "en" else g
            elif op == "D":
                v = _date(g, i)
            elif op == "J":
                v = TX.JOURS[lang][TX.JOURS_FR.index(g.lower())] if g.lower() in TX.JOURS_FR else None
                if v and g[:1].isupper():
                    v = v[:1].upper() + v[1:]
            else:
                v = TX.MOIS[lang][TX.MOIS_FR.index(g.lower())] if g.lower() in TX.MOIS_FR else None
            if v is None:
                rate.append(g)
                return ""
            return v
        out = re.sub(r"\{(\?(\d) ([^}]*))\}|\{([tdDJM]?)(\d)\}", rend, sorties[i])
        if not rate:
            return out
    if " · " in s or s.startswith("· ") or s.endswith(" ·"):
        parts = re.split(r"( ?· ?)", s)
        out = []
        for k, p in enumerate(parts):
            v = p if k % 2 or not p else tr(p, lang)
            if v is None:
                return None
            out.append(v)
        return "".join(out)
    if not any(c.isalpha() for c in s) or s in NEUTRES or re.match(MESURE, s):
        return s
    return None


# ---------- lecture d'une page : textes visibles et contexte ----------
JETON = re.compile(r"(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]*>)", re.S)
VIDES = {"meta", "link", "br", "img", "input", "hr", "source", "!doctype", "area", "base", "col", "wbr", "path", "circle", "line"}
ATTRS = ("placeholder", "aria-label", "title", "alt")


def _attr(balise, nom):
    m = re.search(r'\s%s="([^"]*)"' % nom, balise)
    return html.unescape(m.group(1)) if m else None


def parcours(page: str):
    """Rend (jetons, textes, attributs) pour le corps de la page. Un texte sous data-nom, data-chapo,
    data-fr-seul ou data-pl n'est pas rendu : nom propre, texte du bloc de la page, masqué, sélecteur."""
    debut = page.find("<body")
    jetons = JETON.split(page[debut:])
    pile, textes, attributs = [], [], []
    for k, j in enumerate(jetons):
        if k % 2:
            if j.startswith(("<!--", "<script", "<style")):
                continue
            if j.startswith("</"):
                nom = j[2:-1].strip().lower()
                for n in range(len(pile) - 1, -1, -1):
                    if pile[n][0] == nom:
                        del pile[n:]
                        break
                continue
            nom = re.match(r"<\s*([!\w-]+)", j).group(1).lower()
            ignore = bool(re.search(r"\sdata-(?:nom|chapo|fr-seul|pl)\b", j)) or (pile[-1][1] if pile else False)
            if not ignore:
                for a in ATTRS:
                    v = _attr(j, a)
                    if v and propre(v):
                        attributs.append((a, propre(v)))
            if nom not in VIDES and not j.endswith("/>"):
                pile.append((nom, ignore))
        elif j.strip() and not (pile and pile[-1][1]):
            textes.append((k, propre(html.unescape(j))))
    return jetons, textes, attributs


# ---------- marquage des fiches ----------
def _marque(balise_ouvrante: str, quoi: str) -> str:
    return balise_ouvrante if quoi in balise_ouvrante else balise_ouvrante[:-1] + f' {quoi}="1">'


def _valeur_traduisible(libelle: str, valeur: str) -> bool:
    v = propre(html.unescape(re.sub(r"<[^>]+>", "", valeur)))
    if libelle == "Description":
        return False
    if libelle == "Horaires":
        return bool(HEURES.match(v))
    return all(tr(v, l) is not None for l in LG)


def marquer(page: str, est_story: bool) -> str:
    """Pose data-nom (noms propres), data-fr-seul (texte libre intraduisible) sur le corps."""
    i = page.find("<body")
    tete, corps = page[:i], page[i:]
    # noms des ports : liens vers une fiche, titre et cartouche d'une fiche
    corps = re.sub(r'<a (?:class="nom" )?href="/ports/(?!index\.html|escale\.html)[^"#]+\.html"[^>]*>',
                   lambda m: _marque(m.group(0), "data-nom"), corps)
    if not est_story:
        corps = re.sub(r'<p class="cp1">', '<p class="cp1" data-nom="1">', corps)
        if '<p class="sous">' in corps and 'id="pays-' not in corps and "<h2>Informations</h2>" in corps:
            corps = corps.replace("<h1>", '<h1 data-nom="1">', 1)
    m = re.search(r'<nav class="fil">(.*?)</nav>', corps, re.S)
    if m and "data-nom" not in m.group(1) and 'class="carte-haut"' in corps or m and 'class="pos">Latitude' in corps and "data-nom" not in m.group(1):
        fil = m.group(1)
        k = fil.rfind("› ")
        if k >= 0:
            corps = corps[:m.start(1)] + fil[:k + 2] + f'<span data-nom="1">{fil[k + 2:]}</span>' + corps[m.end(1):]

    def ligne(m):
        libelle = html.unescape(m.group(2))
        td = m.group(3)
        if libelle in LIGNES_NOMS:
            return f'<tr><th>{m.group(2)}</th>{_marque("<td>", "data-nom")}{td}</td></tr>'
        if not _valeur_traduisible(libelle, td):
            return f'<tr data-fr-seul="1"><th>{m.group(2)}</th><td>{td}</td></tr>'
        if libelle == "Horaires":
            return f'<tr><th>{m.group(2)}</th><td data-nom="1">{td}</td></tr>'
        return m.group(0)
    if 'id="pays-' not in corps:
        corps = re.sub(r"<tr( data-fr-seul=\"1\")?><th>([^<]*)</th><td>(.*?)</td></tr>", ligne, corps, flags=re.S)
    return tete + corps


# ---------- le texte propre à une fiche : titre et chapô ----------
def _fiche(page: str):
    """Les données d'une fiche, lues dans la page (les deux mises en page)."""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    sous = re.search(r'<p class="sous">(.*?)</p>', page, re.S)
    s = propre(html.unescape(re.sub(r"<span.*?</span>", "", sous.group(1), flags=re.S))).strip(" ·").split(" · ")
    pos = re.search(r'<span class="pos"[^>]*>([^<]*)</span>', page)
    if not pos:
        pos = re.search(r"par ([\d.]+° [NS], [\d.]+° [EO])", html.unescape(page))
    d = {"nom": html.unescape(h1.group(1)), "type": s[0], "pays": s[1] if len(s) > 1 else "",
         "pos": pos.group(1) if pos else ""}
    m = re.search(r"<h2>Ports les plus proches</h2>\s*<ul><li><a [^>]*>(.*?)</a> — ([^<]*)</li>", page)
    d["proche"] = (html.unescape(m.group(1)), propre(html.unescape(m.group(2)))) if m else None
    corps = html.unescape(page[page.find("<main"):])
    m = re.search(r"Le lieu habité le plus proche est (.{1,90}?), à ([\d,]+ (?:m|km)) ((?:au|à l')[ \w'-]*?)\.", corps)
    d["lieu"] = m.groups() if m else None
    t = re.search(r"<h2>Informations</h2>\s*<table>(.*?)</table>", page, re.S)
    d["infos"] = ([html.unescape(x) for x in re.findall(r"<tr><th>([^<]*)</th>", t.group(1))] if t else [])
    t = re.search(r"<h2>Autour du port</h2>\s*<table>(.*?)</table>", page, re.S)
    d["autour"] = []
    if t:
        for lib, val in re.findall(r"<tr><th>([^<]*)</th><td>(.*?)</td></tr>", t.group(1)):
            m = re.search(r"([\d,]+ (?:m|km)) (?:au|à l')[ \w'-]*$", html.unescape(val))
            if m:
                d["autour"].append((html.unescape(lib), m.group(1)))
    return d


PHRASES = {
    "en": ("{n} — {t}{p}.", "Position: {x}.", "Nearest port: {n}, {d}.", "Nearest inhabited place: {n}, {d}.", "Details listed below: {l}.", "Nearby: {l}."),
    "de": ("{n} — {t}{p}.", "Position: {x}.", "Nächster Hafen: {n}, {d}.", "Nächster bewohnter Ort: {n}, {d}.", "Unten aufgeführte Angaben: {l}.", "In der Umgebung: {l}."),
    "it": ("{n} — {t}{p}.", "Posizione: {x}.", "Porto più vicino: {n}, {d}.", "Località abitata più vicina: {n}, {d}.", "Dati riportati qui sotto: {l}.", "Nei dintorni: {l}."),
    "es": ("{n} — {t}{p}.", "Posición: {x}.", "Puerto más cercano: {n}, {d}.", "Lugar habitado más cercano: {n}, {d}.", "Datos que figuran más abajo: {l}.", "En los alrededores: {l}."),
    "pt": ("{n} — {t}{p}.", "Posição: {x}.", "Porto mais próximo: {n}, {d}.", "Localidade mais próxima: {n}, {d}.", "Dados indicados abaixo: {l}.", "Nas proximidades: {l}."),
}
TITRE = {"en": "port guide: coordinates, information, nearby ports", "de": "Hafenseite: Koordinaten, Infos, Häfen in der Nähe",
         "it": "scheda del porto: coordinate, informazioni, porti vicini", "es": "ficha del puerto: coordenadas, información, puertos cercanos",
         "pt": "ficha do porto: coordenadas, informações, portos próximos"}
COORD = {"en": "coordinates, information, nearby ports", "de": "Koordinaten, Infos, Häfen in der Nähe", "it": "coordinate, informazioni, porti vicini",
         "es": "coordenadas, información, puertos cercanos", "pt": "coordenadas, informações, portos próximos"}


def bloc_fiche(page: str, titre_fr: str) -> dict:
    d = _fiche(page)
    homonyme = re.search(r" — ([\d.]+°[NS] [\d.]+°[EO]) \(", titre_fr)
    out = {}
    for l in LG:
        ph = PHRASES[l]
        pays = tr(d["pays"], l) if d["pays"] else ""
        typ = tr(d["type"], l)
        if typ is None or pays is None:
            raise ValueError(f"type ou pays sans traduction : {d['type']} / {d['pays']}")
        suite = f" ({pays})" if pays else ""
        p = [ph[0].format(n=d["nom"], t=typ, p=", " + pays if pays else "")]
        if d["pos"]:
            p.append(ph[1].format(x=tr(propre(html.unescape(d["pos"])), l) or d["pos"]))
        if d["proche"]:
            p.append(ph[2].format(n=d["proche"][0], d=tr(d["proche"][1], l)))
        if d["lieu"]:
            n, dist, cap = d["lieu"]
            p.append(ph[3].format(n=n, d=tr(f"{dist} {cap}", l)))
        infos = [tr(x, l) for x in d["infos"]]
        if infos:
            p.append(ph[4].format(l=", ".join(x for x in infos if x)))
        if d["autour"]:
            p.append(ph[5].format(l=", ".join(f"{tr(a, l)} ({tr_dist(b, l)})" for a, b in d["autour"])))
        if homonyme:
            pos = homonyme.group(1)
            if pos.endswith("O") and l in ("en", "de"):
                pos = pos[:-1] + "W"
            elif pos.endswith("E") and l == "de":
                pos = pos[:-1] + "O"
            titre = f"{d['nom']} — {pos}{suite}: {COORD[l]}"
        else:
            titre = f"{d['nom']}{suite} — {TITRE[l]}"
        out[l] = [titre, " ".join(p)]
    return out


def tr_dist(d, l):
    return d.replace(",", ".") if l == "en" else d


# ---------- la page ----------
MARQUE = re.compile(r"<!--pl-debut-->.*?<!--pl-fin-->", re.S)


def _bloc(x: str) -> str:
    return f"<!--pl-debut-->{x}<!--pl-fin-->"


def selecteur() -> str:
    b = "".join(f'<button type="button" data-lang="{l}" lang="{l}" title="{site_blocks.NOMS_LANGUES.get(l, l)}">{l.upper()}</button>' for l in TOUTES)
    return f'<div id="langues" class="pl-langues" data-pl="1" role="group" aria-label="Language">{b}</div>'


def hreflang(url: str) -> str:
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{url}{"" if l == "fr" else "?lang=" + l}">' for l in TOUTES)
    return alt + f'<link rel="alternate" hreflang="x-default" href="{url}">'


# remplacements dans les scripts des pages : (avant, après)
JS_CARTE = [
    ("s[3] + ' · ' + c2[1] + ' · ' + s[4] + ' km'", "smPortsT(s[3]) + ' · ' + smPortsT(c2[1]) + ' · ' + s[4] + ' km'"),
    ("s[3]+' · '+c2[1]+' · '+s[4]+' km'", "smPortsT(s[3])+' · '+smPortsT(c2[1])+' · '+s[4]+' km'"),
]
GMAP = re.compile(r'<script async src="(https://maps\.googleapis\.com/maps/api/js\?[^"]*?)&amp;language=fr&amp;region=FR&amp;callback=__carteFiche"></script>')


def _gmap(m):
    debut = m.group(1).replace("&amp;", "&")
    return ("<script>(function(){var s=document.createElement('script');s.async=true;"
            f"s.src='{debut}&language='+(window.smPortsLangue||'fr')+'&region=FR&callback=__carteFiche';"
            "document.body.appendChild(s)})();</script>")


JS_PORTS = [
    ("function nomPays(c){return (window.smPays&&window.smPays.nom(c))||c}",
     "function smL(s){return window.smPortsT?window.smPortsT(s):s}\n"
     "var LP=window.smPortsLangue||'fr';\n"
     "function nomPays(c){if(LP!=='fr'&&window.smPays){for(var k in window.smPays.ISO){if(window.smPays.ISO[k]===c){try{return new Intl.DisplayNames([LP],{type:'region'}).of(k)}catch(e){}}}}"
     "return (window.smPays&&window.smPays.nom(c))||c}"),
    ("o.value=p;o.textContent=p;$('t')", "o.value=p;o.textContent=LP==='fr'?p:smL(typeFr(p));$('t')"),
    ("$('geo').textContent='Rien encore pour '+nomPays(c)+' : la base couvre '+ps.length+' pays.';",
     "$('geo').textContent=smL('Rien encore pour')+' '+nomPays(c)+smL(': la base couvre')+' '+ps.length+' '+smL('pays.');"),
    ("$('cpt').textContent=res.length+' port'+(res.length>1?'s':'');", "$('cpt').textContent=res.length+' '+smL(res.length>1?'ports':'port');"),
    ("a.title='Ouvrir la fiche de '+d[1];", "a.title=smL('Ouvrir la fiche de')+' '+d[1];"),
    ("m.textContent=[d[14]||nomPays(d[2]),d[5],d[12]!=='emodnet'&&d[11]?d[11]+' places':'',d[7]?'VHF '+d[7]:'',d[8]?'carburant':'',d[9]?'eau':'']",
     "m.textContent=[LP==='fr'?(d[14]||nomPays(d[2])):(nomPays(d[2])||d[14]),LP==='fr'?d[5]:smL(typeFr(d[5])),d[12]!=='emodnet'&&d[11]?d[11]+' '+smL('places'):'',d[7]?'VHF '+d[7]:'',d[8]?smL('carburant'):'',d[9]?smL('eau'):'']"),
    ("li.title='Voir sur la carte';", "li.title=smL('Voir sur la carte');"),
    ("$('carte-inf').textContent='aucun port avec ce filtre';", "$('carte-inf').textContent=smL('aucun port avec ce filtre');"),
    ("$('carte-inf').textContent=lus+(lus>1?' ports affichés':' port affiché')+' sur '+res.length;",
     "$('carte-inf').textContent=lus+' '+smL(lus>1?'ports affichés':'port affiché')+' '+smL('sur')+' '+res.length;"),
    ("?'Port sans nom':d[1]}", "?smL('Port sans nom'):d[1]}"),
    ("function typeFr(t){return TYPES[t]||t||''}\nfunction places(n){return n+(n>1?' places':' place')}",
     "function typeFr(t){return TYPES[t]||t||''}\nfunction places(n){return n+' '+smL(n>1?'places':'place')}"),
    ("(lon>=0?'E':'O');", "(lon>=0?(LP==='de'?'O':'E'):(LP==='en'||LP==='de'?'W':'O'));"),
    ("p1.textContent=[nomPays(d[2]),typeFr(d[5])]", "p1.textContent=[nomPays(d[2]),smL(typeFr(d[5]))]"),
    ("d[7]?'VHF canal '+d[7]:'',d[8]?'carburant':'',d[9]?'eau potable':'']", "d[7]?smL('VHF canal')+' '+d[7]:'',d[8]?smL('carburant'):'',d[9]?smL('eau potable'):'']"),
    ("l.textContent='Site du port';", "l.textContent=smL('Site du port');"),
    ("$('carte-inf').textContent='les fonds de la mer, et les noms';", "$('carte-inf').textContent=smL('les fonds de la mer, et les noms');"),
    # les noms de mers, villes et lacs de la carte sont en français : on ne les dessine qu'en français
    ("function noms(x,X,Y,W,H,larg){\n", "function noms(x,X,Y,W,H,larg){\n  if(LP!=='fr')return;\n"),
    ("var km=hav(A,B);$('res').textContent=A[1]+' → '+B[1]+' : '+Math.round(km)+' km, soit '+(km/1.852).toFixed(0)+' milles nautiques (vol d\\'oiseau)'}",
     "var km=hav(A,B);$('res').textContent=A[1]+' → '+B[1]+' : '+Math.round(km)+' '+smL('km, soit')+' '+(km/1.852).toFixed(0)+' '+smL('milles nautiques (vol d\\'oiseau)')}"),
    ("function stop(m){b.textContent=m;setTimeout(function(){b.textContent='Me localiser'},5000)}",
     "function stop(m){b.textContent=m;setTimeout(function(){b.textContent=smL('Me localiser')},5000)}"),
    ("return stop('Position indisponible');", "return stop(smL('Position indisponible'));"),
    ("stop(nom?'Près de '+nom+' · tri par distance':'Position approximative · tri par distance');",
     "stop(nom?smL('Près de')+' '+nom+' '+smL('· tri par distance'):smL('Position approximative · tri par distance'));"),
    ("}).catch(function(){stop('Position indisponible')});", "}).catch(function(){stop(smL('Position indisponible'))});"),
    ("b.textContent='Recherche…';", "b.textContent=smL('Recherche…');"),
    ("stop(nom?'Près de '+nom+' · tri par distance':'Tri du plus proche au plus lointain');",
     "stop(nom?smL('Près de')+' '+nom+' '+smL('· tri par distance'):smL('Tri du plus proche au plus lointain'));"),
]
JS_ESCALE = [
    ("const R = 3440.065;", "const R = 3440.065;\nconst smL = s => window.smPortsT ? window.smPortsT(s) : s;\nconst LP = window.smPortsLangue || 'fr';\nconst dec = s => LP === 'en' ? s : s.replace('.',',');"),
    ("(d<10 ? d.toFixed(1).replace('.',',') : Math.round(d))", "(d<10 ? dec(d.toFixed(1)) : Math.round(d))"),
    ("return t.getHours().toString().padStart(2,'0')+'h'+", "return t.getHours().toString().padStart(2,'0')+(LP==='fr'?'h':':')+"),
    ("$('etat').textContent = 'Dites d’où vous partez : un nom de port, ou « autour de moi ».';", "$('etat').textContent = smL('Dites d’où vous partez : un nom de port, ou « autour de moi ».');"),
    ("? trouve.length + ' port' + (trouve.length>1?'s':'') + ' dans ' + rayon + ' NM'", "? trouve.length + ' ' + smL(trouve.length>1?'ports':'port') + ' ' + smL('dans') + ' ' + rayon + ' NM'"),
    (": ' · tirant ' + tirant.toFixed(2).replace('.',',') + ' m')", ": ' ' + smL('· tirant') + ' ' + dec(tirant.toFixed(2)) + ' m')"),
    (": 'Aucun port dans ce rayon. Élargissez.';", ": smL('Aucun port dans ce rayon. Élargissez.');"),
    ("map(([,nom]) => '<span>'+nom+'</span>')", "map(([,nom]) => '<span>'+smL(nom)+'</span>')"),
    ("+ '<div class=\"meta\">cap '+Math.round(c)+'° '+CARD[Math.round(c/45)%8]", "+ '<div class=\"meta\">'+smL('cap')+' '+Math.round(c)+'° '+smL(CARD[Math.round(c/45)%8])"),
    ("+ ' · arrivée vers '+arrivee(d/v) + ' · ' + p.p + (p.l ? ' · près de ' + p.l : '') + '</div>'",
     "+ ' '+smL('· arrivée vers')+' '+arrivee(d/v) + ' · ' + smL(p.p) + (p.l ? ' '+smL('· près de')+' ' + p.l : '') + '</div>'"),
    ("$('etat').textContent = 'Port inconnu. Choisissez-le dans la liste, ou utilisez « Autour de moi ».'; }", "$('etat').textContent = smL('Port inconnu. Choisissez-le dans la liste, ou utilisez « Autour de moi ».'); }"),
    ("$('etat').textContent = 'Votre navigateur ne donne pas la position : tapez un nom de port.';", "$('etat').textContent = smL('Votre navigateur ne donne pas la position : tapez un nom de port.');"),
    ("$('etat').textContent = 'Recherche de votre position…';", "$('etat').textContent = smL('Recherche de votre position…');"),
    ("$('etat').textContent = 'Position refusée : tapez un nom de port.'; }", "$('etat').textContent = smL('Position refusée : tapez un nom de port.'); }"),
    ('$(\'etat\').textContent = "Les ports n\'ont pas pu être chargés."; }', '$(\'etat\').textContent = smL("Les ports n\'ont pas pu être chargés."); }'),
]
SCRIPTS = {"ports.html": JS_PORTS, "ports/escale.html": JS_ESCALE}


def genre(rel: str) -> str:
    if rel.startswith("stories/"):
        return "story"
    if rel in ("ports.html", "ports/index.html", "ports/escale.html"):
        return "outil"
    return "fiche"


def poser(page: str, rel: str) -> str:
    g = genre(rel)
    page = MARQUE.sub("", page)
    for avant, apres in SCRIPTS.get(rel, []):
        if apres not in page:
            page = page.replace(avant, apres, 1)
    if g == "fiche":
        for avant, apres in JS_CARTE:
            page = page.replace(avant, apres)
        page = GMAP.sub(_gmap, page)
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', page)
    url = canon.group(1) if canon else f"{URL}/{rel}"
    page = marquer(page, g == "story")
    ajout = ""
    if g == "fiche":
        titre = html.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
        brut = json.dumps(bloc_fiche(page, titre), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        ajout = f'<script type="application/json" id="i18n-ports" data-pl="1">{brut}</script>'
        # le chapô : premier paragraphe sans classe après le titre
        if "data-chapo" not in page:
            debut = page.find('<p class="legende">')
            debut = page.find("</p>", debut) if debut >= 0 else page.find('<p class="sous">') + 10
            k = page.find("<p>", debut)
            fin = page.find("<h2>Informations</h2>")
            if not 0 <= k < fin:
                raise ValueError("chapô introuvable")
            page = page[:k] + '<p data-chapo="1">' + page[k + 3:]
    page = page.replace("</head>", _bloc(hreflang(url) + '<script src="/js/ports-langues.js"></script>') + "</head>", 1)
    # Le bandeau « site en construction » part avec le sélecteur, dans le même bloc marqué : un seul
    # écrivain pour ces trois familles (ports.html, fiches de ports, stories) — 02/12/2026, tâche 80.
    # `display:contents` : le <p> reste collant par rapport au corps de la page, pas au conteneur.
    # Si la page a déjà le sien (ports.html, posé par accueil_site.poser_entete_partout), pas de second.
    deja = 'class="avis-construction"' in page
    avis = "" if deja else ('<div data-pl="1" style="display:contents">'
                            + site_blocks.avis_construction(sans_barre=True) + "</div>")
    ancre = r"<body[^>]*>"
    if g != "story" and peau_d5_ports.MARQUE in page:       # D5 : la barre d'abord, le bandeau habillé par le socle
        avis = peau_d5_ports.sans_style_avis(avis)
        ancre = r'<header class="entete">.*?</header>'
    page = re.sub(ancre, lambda m: m.group(0) + _bloc(avis + selecteur()), page, count=1, flags=re.S)
    if ajout:
        page = page.replace("</body>", _bloc(ajout) + "</body>", 1)
    return page


# ---------- le script partagé ----------
JS = r"""/* Écrit par scripts/ports_i18n.py : ne pas retoucher à la main. */
(function(){
var LG=__LG__, T=__DICO__, M=__MOTIFS__, MOIS=__MOIS__, MOIS_FR=__MOISFR__, JOURS=__JOURS__, JOURS_FR=__JOURSFR__, DATE=__DATE__, NEUTRES=__NEUTRES__, MESURE=new RegExp(__MESURE__);
var lang=window.smLangue?window.smLangue():'fr';
if(LG.indexOf(lang)<0)lang='fr';
var i=LG.indexOf(lang);
M=M.map(function(m){return [new RegExp(m[0]),m[1]]});
function tr(s){
  if(Object.prototype.hasOwnProperty.call(T,s))return T[s][i];
  for(var k=0;k<M.length;k++){
    var m=M[k][0].exec(s); if(!m)continue;
    var rate=false;
    var out=M[k][1][i].replace(/\{(\?(\d) ([^}]*))\}|\{([tdDJM]?)(\d)\}/g,function(x,a,cond,texte,op,n){
      if(cond!==undefined&&cond!=='')return m[+cond]?' '+texte:'';
      var g=m[+n],v=null,p;
      if(!op)v=g;
      else if(op==='t')v=tr(g);
      else if(op==='d')v=lang==='en'?g.replace(/,/g,'.'):g;
      else if(op==='D'){p=/^(\d+) (\S+) (\d{4})$/.exec(g);
        if(p&&MOIS_FR.indexOf(p[2].toLowerCase())>=0)v=DATE[lang].replace('{n}',String(+p[1])).replace('{m}',MOIS[lang][MOIS_FR.indexOf(p[2].toLowerCase())]).replace('{a}',p[3]);}
      else if(op==='J'){p=JOURS_FR.indexOf(g.toLowerCase());
        if(p>=0){v=JOURS[lang][p];if(g.charAt(0)!==g.charAt(0).toLowerCase())v=v.charAt(0).toUpperCase()+v.slice(1);}}
      else{p=MOIS_FR.indexOf(g.toLowerCase());if(p>=0)v=MOIS[lang][p];}
      if(v===null){rate=true;return '';}
      return v;
    });
    if(!rate)return out;
  }
  if(s.indexOf(' · ')>=0||s.indexOf('· ')===0||/ ·$/.test(s)){
    var parts=s.split(/( ?· ?)/),res='';
    for(var j=0;j<parts.length;j++){var v2=(j%2||!parts[j])?parts[j]:tr(parts[j]);if(v2===null)return null;res+=v2;}
    return res;
  }
  if(!/\p{L}/u.test(s)||NEUTRES.indexOf(s)>=0||MESURE.test(s))return s;
  return null;
}
window.smPortsLangue=lang;
window.smPortsT=function(s){if(lang==='fr')return s;var v=tr(String(s));return v===null?s:v;};
function propre(s){return s.replace(/\s+/g,' ').trim();}
function meta(sel,v){var x=document.querySelector(sel);if(x&&v)x.setAttribute('content',v);}
function resume(t){if(t.length<=190)return t;var c=t.slice(0,190),f=c.lastIndexOf('. ');return f>=95?c.slice(0,f+1):c.replace(/[ ,;:]+$/,'')+'…';}
function traduire(){
  var sauf='script,style,[data-nom],[data-chapo],[data-fr-seul],[data-pl],#liste,#fiche-c,#dl,#dp,#p,#t,#res,#g,#etat,.copyright-site';
  var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null),n,noeuds=[];
  while((n=w.nextNode()))noeuds.push(n);
  noeuds.forEach(function(x){
    var s=propre(x.nodeValue); if(!s||(x.parentElement&&x.parentElement.closest(sauf)))return;
    var v=tr(s); if(v===null||v===s)return;
    x.nodeValue=(/^\s/.test(x.nodeValue)?' ':'')+v+(/\s$/.test(x.nodeValue)?' ':'');
  });
  ['placeholder','aria-label','title','alt'].forEach(function(a){
    document.body.querySelectorAll('['+a+']').forEach(function(x){
      if(x.closest('[data-nom],[data-pl],[data-fr-seul],#liste'))return;
      var v=tr(propre(x.getAttribute(a)));if(v!==null)x.setAttribute(a,v);
    });
  });
  /* première option des menus de ports.html : le reste est rempli par la page */
  ['p','t'].forEach(function(id){var s=document.getElementById(id);if(s&&s.options&&s.options.length&&!s.options[0].value){var v=tr(propre(s.options[0].textContent));if(v!==null)s.options[0].textContent=v;}});
  var bloc=document.getElementById('i18n-ports'),d=bloc?JSON.parse(bloc.textContent)[lang]:null,titre,desc;
  if(d){
    titre=d[0];desc=resume(d[1]);
    var c=document.querySelector('[data-chapo]');if(c)c.textContent=d[1];
  }else{
    titre=tr(propre(document.title));
    var md=document.querySelector('meta[name="description"]');desc=md?tr(propre(md.content)):null;
  }
  if(titre){document.title=titre;meta('meta[property="og:title"]',titre);meta('meta[property="og:image:alt"]',titre);}
  if(desc){meta('meta[name="description"]',desc);meta('meta[property="og:description"]',desc);}
  var canon=document.querySelector('link[rel="canonical"]'),url=null;
  if(canon){url=canon.href.split('?')[0]+'?lang='+lang;canon.href=url;meta('meta[property="og:url"]',url);}
  meta('meta[property="og:locale"]',__OG__[lang]);
  document.querySelectorAll('script[type="application/ld+json"]').forEach(function(s){
    try{var j=JSON.parse(s.textContent);
      if(url&&j.url)j.url=url;
      if(j.inLanguage)j.inLanguage=lang;
      if(titre&&j['@type']!=='Place'&&j.name)j.name=titre;
      if(desc&&j.description)j.description=d?d[1]:desc;
      if(j['@graph'])j['@graph'].forEach(function(g){if(g.inLanguage)g.inLanguage=lang;if(g['@type']==='CollectionPage'){if(titre)g.name=titre;if(desc&&g.description)g.description=desc;}});
      s.textContent=JSON.stringify(j);
    }catch(e){}
  });
}
var css=document.createElement('style');
css.textContent='.pl-langues{display:flex;gap:4px;justify-content:flex-end;flex-wrap:wrap;padding:8px 12px 0}.pl-langues button{font:600 12px system-ui,sans-serif;color:#9db2c6;background:transparent;border:1px solid rgba(255,255,255,.22);border-radius:999px;padding:5px 9px;cursor:pointer;width:auto}.pl-langues button[aria-pressed="true"]{background:#e23a3e;border-color:#e23a3e;color:#fff}'+(lang==='fr'?'':'[data-fr-seul]{display:none!important}html.pl-attente body{visibility:hidden}');
document.head.appendChild(css);
document.documentElement.lang=lang;
/* pas de clignotement français : la page n'apparaît qu'une fois traduite (3 s au plus) */
if(lang!=='fr'){document.documentElement.classList.add('pl-attente');setTimeout(montrer,3000);}
function montrer(){document.documentElement.classList.remove('pl-attente');}
function demarrer(){
  document.querySelectorAll('#langues button').forEach(function(b){
    var l=b.getAttribute('data-lang');
    b.setAttribute('aria-pressed',String(l===lang));
    b.addEventListener('click',function(){
      if(window.smChoisirLangue)window.smChoisirLangue(l);
      var u=new URL(location.href);u.searchParams.set('lang',l);location.href=u.toString();
    });
  });
  try{if(lang!=='fr')traduire();}finally{montrer();}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',demarrer);else demarrer();
})();
"""
OG = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES", "pt": "pt_PT"}


def script_partage() -> str:
    detecteur = re.sub(r"^\s*<script[^>]*>|</script>\s*$", "", site_blocks.script_langue())
    j = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    js = JS
    for cle, val in (("__LG__", LG), ("__DICO__", DICO), ("__MOTIFS__", TX.MOTIFS), ("__MOISFR__", TX.MOIS_FR), ("__MOIS__", TX.MOIS),
                     ("__JOURSFR__", TX.JOURS_FR), ("__JOURS__", TX.JOURS), ("__DATE__", TX.DATE), ("__NEUTRES__", sorted(NEUTRES)),
                     ("__MESURE__", MESURE), ("__OG__", OG)):
        js = js.replace(cle, j(val))
    return detecteur + "\n" + js


# ---------- sitemaps ----------
def alternates_sitemap(f: Path) -> int:
    """Ajoute les alternates aux adresses de ports et de stories d'un sitemap. Idempotent."""
    if not f.exists():
        return 0
    t = f.read_text(encoding="utf-8")
    n = 0

    def une(m):
        nonlocal n
        loc, reste = m.group(1), re.sub(r"<xhtml:link [^>]*/>", "", m.group(2))
        if not re.match(re.escape(URL) + r"/(?:ports\.html$|ports(?:/|$)|stories/)", loc):
            return m.group(0)
        n += 1
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{loc}{"" if l == "fr" else "?lang=" + l}"/>' for l in TOUTES)
        return f"<url><loc>{loc}</loc>{reste}{alt}</url>"
    t = re.sub(r"<url><loc>([^<]+)</loc>(.*?)</url>", une, t, flags=re.S)
    if n and "xmlns:xhtml=" not in t:
        t = t.replace("<urlset ", '<urlset xmlns:xhtml="http://www.w3.org/1999/xhtml" ', 1)
    f.write_text(t, encoding="utf-8")
    return n


def pages(site: Path):
    for nom in ["ports.html"] if (site / "ports.html").exists() else []:
        yield nom
    for dossier in ("ports", "stories"):
        if (site / dossier).is_dir():
            for nom in sorted(os.listdir(site / dossier)):
                if nom.endswith(".html"):
                    yield f"{dossier}/{nom}"


def appliquer(site: Path = SITE, seulement=None) -> tuple[int, int, list]:
    (site / "js").mkdir(exist_ok=True)
    (site / "js" / "ports-langues.js").write_text(script_partage(), encoding="utf-8")
    vues = ecrites = 0
    rates = []
    for rel in pages(site):
        if seulement and not seulement(rel):
            continue
        p = site / rel
        avant = p.read_text(encoding="utf-8")
        vues += 1
        try:
            apres = poser(avant, rel)
        except Exception as e:  # une page qu'on ne sait pas lire reste telle quelle, et le contrôle la signale
            rates.append(f"{rel} : {e!r}")
            continue
        if apres != avant:
            tmp = p.with_suffix(".tmp")
            tmp.write_text(apres, encoding="utf-8")
            os.replace(tmp, p)
            ecrites += 1
    for f in list(site.glob("sitemap-ports*.xml")) + [site / "sitemap.xml"]:
        alternates_sitemap(f)
    return vues, ecrites, rates


# ---------- contrôle ----------
def controle(page: str, rel: str, lang: str) -> list[tuple[str, str]]:
    """Les trous d'une page construite dans une langue : liste de (nature, détail)."""
    trous = []
    if f'data-lang="{lang}"' not in page:
        trous.append(("sans data-lang", ""))
    if f'hreflang="{lang}"' not in page:
        trous.append(("sans hreflang", ""))
    if '<script src="/js/ports-langues.js"></script>' not in page:
        trous.append(("sans script de langue", ""))
    if lang == "fr" or trous:
        return trous
    _, textes, attributs = parcours(page)
    for _, s in textes:
        if tr(s, lang) is None:
            trous.append(("texte non traduit", s[:90]))
    for _, s in attributs:
        if tr(s, lang) is None:
            trous.append(("attribut non traduit", s[:90]))
    if genre(rel) == "fiche":
        m = re.search(r'id="i18n-ports"[^>]*>(.*?)</script>', page, re.S)
        x = json.loads(m.group(1)).get(lang) if m else None
        if not x or not all(x) or "data-chapo" not in page:
            trous.append(("titre ou chapô absent", ""))
        if "language=fr&amp;region" in page:
            trous.append(("carte Google forcée en français", ""))
    else:
        t = re.search(r"<title>(.*?)</title>", page, re.S)
        for s in [t.group(1) if t else ""] + re.findall(r'<meta name="description" content="([^"]*)"', page):
            if tr(propre(html.unescape(s)), lang) is None:
                trous.append(("titre ou description non traduit", s[:90]))
    for avant, apres in SCRIPTS.get(rel, []):
        if apres not in page:
            trous.append(("texte de script non branché", avant[:70]))
        for cle in re.findall(r"smL\('((?:[^'\\]|\\.)*)'\)", apres):
            if cle.replace("\\'", "'") not in DICO:
                trous.append(("clé de script sans traduction", cle))
    return trous


def affiche(page: str, rel: str, lang: str) -> str:
    """Le texte qu'un lecteur voit dans la langue (noms propres compris, éléments masqués exclus)."""
    corps = page[page.find("<body"):]
    corps = MARQUE.sub("", corps)
    corps = re.sub(r"<tr data-fr-seul.*?</tr>", " ", corps, flags=re.S)
    m = re.search(r'id="i18n-ports"[^>]*>(.*?)</script>', page, re.S)
    bloc = json.loads(m.group(1)).get(lang) if m else None
    if bloc:
        corps = re.sub(r'<p data-chapo="1">.*?</p>', lambda _: f'<p data-chapo="1">{echappe(bloc[1])}</p>', corps, flags=re.S)
    jetons, textes, _ = parcours(corps)
    for k, s in textes:
        jetons[k] = echappe(tr(s, lang) or s)
    sortie = [html.unescape(j) for k, j in enumerate(jetons) if k % 2 == 0 and j.strip()]
    return "\n".join(([bloc[0]] if bloc else []) + sortie)


def main() -> int:
    if "--voir" in sys.argv:
        rel, lang = sys.argv[sys.argv.index("--voir") + 1:][:2]
        print(affiche((SITE / rel).read_text(encoding="utf-8"), rel, lang))
        return 0
    if "--essai" in sys.argv:                         # pose en mémoire sur les pages nommées, rien d'écrit
        for rel in sys.argv[sys.argv.index("--essai") + 1:]:
            p = poser((SITE / rel).read_text(encoding="utf-8"), rel)
            print("=====", rel, "idempotent" if poser(p, rel) == p else "NON IDEMPOTENT", len(p.encode()))
            for lang in LG:
                print(lang, controle(p, rel, lang)[:12])
            print(affiche(p, rel, "it")[:2500])
        return 0
    vues, ecrites, rates = appliquer(SITE)
    print(f"pages lues {vues}, écrites {ecrites}, en échec {len(rates)}")
    for r in rates[:20]:
        print("  ", r)
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
