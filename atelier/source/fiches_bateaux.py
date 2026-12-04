#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Seul écrivain des fiches bateaux (tâche 58, Nicolas 26/11/2026).

Source unique : site/bateaux-fiches.json. Appelé par `accueil_site.sortir_le_site` ; aucun HTML de fiche
n'est écrit à la main. Écrit :
  site/bateaux/<slug>.html            les fiches qui passent le seuil
  site/bateaux/index.html             le sommaire, par chantier puis par taille
  site/sitemap-bateaux.xml            une <loc> par fiche publiée (le sommaire est dans sitemap.xml)
  site/bateaux-file-attente.json      les fiches sous le seuil : non publiées, hors sitemap
  un bloc « fiches bateaux » (balisé, idempotent) dans lexique/<mot>.html et cours-*.html (fr)

LANGUES (tâche 41) : chaque page porte le français dans le HTML et les cinq autres langues dans un bloc JSON
(`?lang=xx`), posé par site/js/fiches-bateaux.js (écrit ici). Textes : bateaux_i18n*.py. Une traduction
manquante retire la langue de la fiche (ni bloc ni hreflang) : jamais de français sous une autre étiquette.
Les fiches `origine = classe` (scripts/fiches_bateaux_classes.py) partent dès 3 cotes sourcées.

SEUIL (ordre de Nicolas, 26/11/2026 au soir) : nom + constructeur + 5 cotes chiffrées, chacune avec son URL
et sa date. Une valeur sans source ne compte pas. Une divergence ne bloque pas : elle s'écrit.
Les fiches `origine = wikipedia-en` viennent de scripts/fiches_bateaux_import.py, les fiches
`origine = chantier` de scripts/fiches_bateaux_chantiers.py, les fiches
`origine = wikipedia-autre` (sv, nl, de, da, it, es, ru, pl) de scripts/fiches_bateaux_autres.py.
IMAGES : 0 à 2 par fiche, jamais bloquant (champ images[] = {fichier, auteur, licence, url_source, date}).

    python3 scripts/fiches_bateaux.py           # écrit dans la copie
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import sys
from pathlib import Path

RACINE = Path(os.environ.get("SITE_ROOT") or Path(__file__).resolve().parent.parent)
SITE = RACINE / "projets" / "sailingmore" / "site"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bateaux_i18n as I18N                      # noqa: E402
from bateaux_i18n_notes import ALIAS, NOTES      # noqa: E402
import jsonld
import site_blocks                               # noqa: E402
LANGUES = site_blocks.LANGUES
OG = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES", "pt": "pt_PT"}
CLASSE_MIN = 3
URL = "https://sailingmore.fr"
DATE = "2026-12-04"
COTES = ["loa_m", "hull_length_m", "lwl_m", "beam_m", "draft_min_m", "draft_max_m", "deplacement_kg", "lest_kg",
         "tirant_air_m", "voilure_m2", "gv_m2", "genoese_m2",
         "poids_coque_kg", "voilure_pres_m2", "spi_m2"]
COTES_MIN = 5
MAILLAGE, MEME_CHANTIER = 5, 2      # bateaux liés en fin de fiche, dont au plus 2 du même chantier
LICENCES = {"CC0", "CC-BY", "CC-BY-SA", "presse-autorisee", "photo-maison"}
COURSE = {"jeanneau-sun-fast-3200", "jeanneau-sun-fast-3600", "beneteau-first-31-7", "beneteau-first-34-7",
          "beneteau-first-36-7", "x-332", "x-35"}   # classes et séries qui courent (ORC/IRC, monotypes)
MARQUE = re.compile(r"<!--fiches-bateaux-->.*?<!--/fiches-bateaux-->", re.S)

# lexique (pages par mot), cours : chemins relatifs à site/
LEX = {"quille": "lexique/quille.html", "lest": "lexique/lest.html", "deplacement": "lexique/deplacement.html",
       "tirant": "lexique/tirant-d-eau.html", "stabilite": "lexique/stabilite.html", "gite": "lexique/gite.html",
       "croisiere": "lexique/voilier-de-croisiere.html", "course": "lexique/voilier-de-course.html",
       "monocoque": "lexique/monocoque.html"}
C_BATEAU = "cours-le-bateau-et-son-vocabulaire.html"
C_REGLER = "cours-regler-les-voiles-et-man-uvrer.html"
C_METEO = "cours-la-meteo.html"


# ───────────────────────────────────────────────────────── données
def normaliser(b: dict) -> dict:
    b = dict(b)
    b["architecte"] = b.get("architecte") or b.get("architect")
    if b.get("production_debut") is None:
        b["production_debut"] = b.get("production_start_year")
    if b.get("production_fin") is None:
        b["production_fin"] = b.get("production_end_year")
    # taille : sert au tri et aux voisinages ; une longueur de coque n'est jamais affichée comme hors-tout
    b["taille_m"] = b.get("loa_m") or b.get("hull_length_m")
    return b


def sources_distinctes(b: dict) -> list[dict]:
    vus, out = set(), []
    for s in b.get("sources", []):
        if s.get("url") and s.get("citation") and s.get("consulte_le") and (s["url"], s["citation"]) not in vus:
            vus.add((s["url"], s["citation"]))
            out.append(s)
    return out


def cotes_sourcees(b: dict) -> set[str]:
    src = {s.get("champ") for s in sources_distinctes(b)}
    out = {c for c in COTES if b.get(c) not in (None, "") and c in src}
    if b.get("draft_min_m") == b.get("draft_max_m"):
        out.discard("draft_max_m")      # la même valeur ne compte pas deux fois
    return out


def est_classe(b: dict) -> bool:
    """Classe de régate sans chantier unique : les 20 du lexique (origine classe) et les monotypes relevés sur Wikipédia."""
    return b.get("origine") == "classe" or bool(b.get("monotype"))


def evaluer(b: dict) -> tuple[bool, str]:
    if est_classe(b):      # une classe n'a pas toujours de chantier unique
        n = len(cotes_sourcees(b))
        seuil = COTES_MIN if b.get("monotype") else CLASSE_MIN     # un monotype importé garde les 5 cotes de Nicolas
        return (True, "") if b.get("nom") and n >= seuil else (False, f"{n} cotes sourcées (seuil classe {seuil})")
    if not (b.get("nom") and b.get("constructeur")):
        return False, "nom ou constructeur absent"
    if not b.get("taille_m"):
        return False, "aucune longueur"
    n = len(cotes_sourcees(b))
    # fiches relevées à la main avant le 30/11 (8 champs, 5 sources) : déjà publiées, on ne les retire pas
    acquise = not b.get("origine") and b.get("releve_le", "2026-11-23") <= "2026-11-26" and n >= 4 \
        and len(sources_distinctes(b)) >= 5 and b.get("architecte") and b.get("confiance") != "basse"
    if n < COTES_MIN and not acquise:
        return False, f"{n} cotes sourcées (seuil {COTES_MIN})"
    return True, ""


def images_valides(b: dict) -> list[dict]:
    """0 à 2 images, jamais bloquant : une entrée incomplète ou sous licence refusée est écartée."""
    out = []
    for im in (b.get("images") or [])[:2]:
        if all(im.get(k) for k in ("fichier", "auteur", "licence", "url_source", "date")) \
                and im["licence"] in LICENCES and (SITE / im["fichier"]).exists():
            out.append(im)
    return out


def charger() -> tuple[list[dict], list[dict]]:
    d = json.loads((SITE / "bateaux-fiches.json").read_text(encoding="utf-8"))
    pub, att = [], []
    for b in map(normaliser, d["bateaux"]):
        ok, raison = evaluer(b)
        (pub if ok else att).append(b if ok else {**b, "raison_file_attente": raison})
    return pub, att


# ───────────────────────────────────────────────────────── mise en forme
def e(x) -> str:
    return html.escape(str(x), quote=True)


def nb(x: float, dec: int = 2, lg: str = "fr") -> str:
    v = f"{x:.{dec}f}"
    return v if lg == "en" else v.replace(".", ",")


def m(x: float, lg: str = "fr") -> str:
    return nb(x, 2, lg) + " m"


def ft(x: float, lg: str = "fr") -> str:
    return nb(x / 0.3048, 1, lg) + " ft"


def kg(x: float, lg: str = "fr") -> str:
    sep = {"fr": " ", "en": ","}.get(lg, ".")
    return f"{int(round(x)):,}".replace(",", sep) + " kg"


def m2(x: float, lg: str = "fr") -> str:
    return nb(x, 2, lg) + " m²"


def T(lg: str, cle: str, **kw) -> str:
    """Aucun repli : une clé absente lève KeyError et la fiche ne sort pas dans cette langue."""
    t = I18N.UI[lg][cle]
    return t.format(**kw) if kw else t


def lien(chemin: str, texte: str, prefixe: str = "../") -> str:
    return f'<a href="{prefixe}{chemin}">{texte}</a>'


def vers(lg: str, quoi: str, texte: str) -> str:
    """Lien vers le lexique, le cours… : en français les pages dédiées, sinon la page multilingue `?lang=`."""
    if lg == "fr":
        fr = {"cours-bateau": C_BATEAU, "cours-regler": C_REGLER, "cours-meteo": C_METEO, "regates": "regates.html",
              "regles": "regles-de-course.html", "lexique": "lexique.html", "cours": "cours.html",
              "catamaran": "lexique/catamaran.html", "trimaran": "lexique/trimaran.html"}
        return lien(fr.get(quoi) or LEX[quoi], texte)
    pages = {"cours-bateau": "cours.html", "cours-regler": "cours.html", "cours-meteo": "cours.html", "cours": "cours.html",
             "regates": "regates.html", "regles": "regles-de-course.html", "lexique": "lexique.html"}
    if quoi in pages:
        return f'<a href="/{pages[quoi]}?lang={lg}">{texte}</a>'
    ancre = LEX[quoi].split("/")[-1][:-5] if quoi in LEX else quoi
    return f'<a href="/lexique.html?lang={lg}#{ancre}">{texte}</a>'


def domaine(u: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", u).split("/")[0]


# une citation rédigée en français n'est affichée que sur la page française
CITATION_FR = re.compile(r"\b(le|la|les|des|du|longueur|largeur|tirant|voilure|chantier|déplacement|avec|pour|mesure|bateau|voilier|"
                         r"lancé|production|exemplaires|dériveur|quille|bau|lège|grand-voile|sur un)\b", re.I)


def ligne_source(s: dict) -> str:
    wiki = f'<span class="wk">{T("fr", "wiki")}</span>' if "wikipedia.org" in s["url"] else ""
    francais = " data-fr" if s["url"].startswith("https://fr.") or CITATION_FR.search(s["citation"]) else ""
    return (f'<li><a href="{e(s["url"])}" rel="nofollow noopener">{e(domaine(s["url"]))}</a> '
            f'<q{francais}>« {e(s["citation"])} »</q> <span class="d">({e(s["consulte_le"])}{wiki})</span></li>')


def cellule(b: dict, champ: str, valeur: str, lg: str) -> str:
    src = [s for s in sources_distinctes(b) if s.get("champ") == champ]
    if not src:
        return f"<td>{valeur}</td>"
    corps = "".join(ligne_source(s) for s in src) if lg == "fr" else ""   # ailleurs : le script reprend la liste
    return f'<td>{valeur}<ul class="src" data-s="{champ}">{corps}</ul></td>'


def architecte(b: dict, lg: str) -> str:
    # « … et Associés » est une raison sociale : elle ne se traduit pas
    return e(re.sub(r" et (?![Aa]ssoci)", lambda _: T(lg, "et"), b["architecte"]))


def borne(b: dict, champ: str) -> str:
    s = (b.get("bornes") or {}).get(champ)
    return f"{s} " if s else ""


def taille(b: dict, lg: str) -> str:
    return borne(b, "loa_m" if b.get("loa_m") else "hull_length_m") + m(b["taille_m"], lg)


def phrase_prod(b: dict, lg: str) -> str:
    d, f = b["production_debut"], b.get("production_fin")
    if f and f != d:
        return T(lg, "prod_de_a", d=d, f=f)
    if f:
        return T(lg, "prod_en", f=f)
    return T(lg, "prod_depuis", d=d)


def phrase_tirant(b: dict, lg: str) -> str:
    lo, hi = b["draft_min_m"], b.get("draft_max_m")
    if hi and abs(hi - lo) > 0.004:
        return T(lg, "tirant_choix", a=m(lo, lg), b=m(hi, lg))
    return T(lg, "tirant_un", a=m(lo, lg))


def kg_par_m(b: dict) -> int:
    return int(round(b["deplacement_kg"] / b["taille_m"]))


def position(b: dict, lg: str) -> str:
    p = b.get("tirant_position")
    return f" ({T(lg, I18N.POSITIONS[p])})" if p else ""


def texte_releve(b: dict, lg: str) -> str:
    """Fiches importées : une phrase par cote présente, rien d'affirmé sur ce que la source ne dit pas."""
    g = b.get("genre")
    if g in ("monocoque", "catamaran", "trimaran"):
        genre = T(lg, f"g_{g}", l=vers(lg, g, T(lg, f"l_{g}")))
    else:
        genre = T(lg, "g_autre")
    longueur = T(lg, "hors_tout" if b.get("loa_m") else "de_coque")
    intro = T(lg, "p_intro", nom=e(b["nom"]), genre=genre, taille=m(b["taille_m"], lg), longueur=longueur, c=e(b["constructeur"]))
    if not b.get("constructeur"):      # monotype sans chantier unique : on retire « , construit par … »
        intro = intro.rsplit(", ", 1)[0]
    s = "<p>" + intro
    if b.get("architecte"):
        s += T(lg, "p_dessin", a=architecte(b, lg))
    s += "."
    if b.get("production_debut"):
        s += " " + T(lg, "p_annee", an=b["production_debut"])
    if b.get("beam_m"):
        s += " " + T(lg, "p_largeur", v=m(b["beam_m"], lg))
    p = [s + "</p>"]
    q = []
    lo, hi = b.get("draft_min_m"), b.get("draft_max_m")
    if lo or hi:
        v = T(lg, "v_entre", a=m(lo, lg), b=m(hi, lg)) if lo and hi and lo != hi else T(lg, "v_de", a=m(lo or hi, lg))
        q.append(T(lg, "p_tirant", l=vers(lg, "tirant", T(lg, "l_tirant")), v=v, pos=position(b, lg)))
    if b.get("deplacement_kg"):
        q.append(T(lg, "p_depl", l=vers(lg, "deplacement", T(lg, "l_depl")), v=kg(b["deplacement_kg"], lg), r=kg_par_m(b),
                   ref=T(lg, "ref_loa" if b.get("loa_m") else "ref_coque")))
    if b.get("lest_kg"):
        part = T(lg, "p_part", n=round(100 * b["lest_kg"] / b["deplacement_kg"])) if b.get("deplacement_kg") else ""
        q.append(T(lg, "p_lest", l=vers(lg, "lest", T(lg, "l_lest")), v=kg(b["lest_kg"], lg), part=part))
    q.append(T(lg, "p_mots", l=vers(lg, "cours-bateau", T(lg, "l_cours_bateau"))))
    # une fiche sans genre, tirant, déplacement ni lest n'aurait qu'un lien : le lexique complète (2 au moins)
    if "".join(p + q).count("<a href=") < 2:
        q.append(T(lg, "p_lexique", l=vers(lg, "lexique", T(lg, "l_lexique"))))
    p.append("<p>" + " ".join(q) + "</p>")
    return "".join(p)


_TERMES: dict = {}


def terme(cle: str) -> dict:
    if not _TERMES:
        d = json.loads((RACINE / "projets/sailingmore/lexique.json").read_text(encoding="utf-8"))
        _TERMES.update({x["cle"]: x for th in d["themes"] for x in th["termes"]})
    return _TERMES[cle]


def texte_classe(b: dict, lg: str) -> str:
    cle = b["slug"]
    lex = f'<a href="/lexique.html{"" if lg == "fr" else "?lang=" + lg}#{cle}">{T(lg, "c_lexique")}</a>'
    phrases = [T(lg, "c_intro", nom=e(b["nom"]), l=lex)]
    if f"c_{cle}" in I18N.UI["fr"]:
        phrases.append(T(lg, f"c_{cle}"))
    if b.get("bornes"):
        phrases.append(T(lg, "c_bornes"))
    phrases.append(T(lg, "p_mots", l=vers(lg, "cours-bateau", T(lg, "l_cours_bateau"))))
    return f'<p>{e(terme(cle)["def"][lg])}</p><p>{" ".join(phrases)}</p>'


def texte(b: dict, lg: str) -> str:
    if b.get("origine") == "classe":
        return texte_classe(b, lg)
    if b.get("origine"):
        return texte_releve(b, lg)
    course = b["slug"] in COURSE
    genre = vers(lg, "course" if course else "croisiere", T(lg, "l_course" if course else "l_croisiere"))
    dessin = T(lg, "h_dessin", a=architecte(b, lg)) if b.get("architecte") else ""
    prod = T(lg, "h_et", p=phrase_prod(b, lg)) if b.get("production_debut") else ""
    # fiches de course : pas de lien météo, à cause de leurs 2 liens régate (8 liens de texte au plus)
    meteo = T(lg, "meteo_court") if course else T(lg, "meteo_long", l=vers(lg, "cours-meteo", T(lg, "l_meteo")))
    p = ["<p>" + T(lg, "h_intro", nom=e(b["nom"]), genre=genre, taille=m(b["loa_m"], lg), dessin=dessin,
                   c=e(b["constructeur"]), prod=prod, larg=m(b["beam_m"], lg)) + "</p>",
         "<p>" + T(lg, "h_tirant", l=vers(lg, "tirant", T(lg, "l_tirant")), phrase=phrase_tirant(b, lg),
                   ld=vers(lg, "deplacement", T(lg, "l_depl")), depl=kg(b["deplacement_kg"], lg), r=kg_par_m(b)) + "</p>",
         "<p>" + T(lg, "h_quille", l=vers(lg, "quille", T(lg, "l_quille")),
                   regler=vers(lg, "cours-regler", T(lg, "l_regler")), meteo=meteo) + "</p>"]
    if course:
        p.append("<p>" + T(lg, "h_regate", a=vers(lg, "regates", T(lg, "l_regates")),
                           b=vers(lg, "regles", T(lg, "l_regles"))) + "</p>")
    return "".join(p)


CSS = """*{box-sizing:border-box}body{margin:0;background:#071c31;color:#eef3f7;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;line-height:1.7}
.page{max-width:46rem;margin:0 auto;padding:2.4rem 1.4rem 5rem}a.retour{color:#9db2c6;text-decoration:none;font-size:12px;letter-spacing:.14em;text-transform:uppercase}
h1{font-size:clamp(1.9rem,6vw,2.7rem);line-height:1.1;margin:1.6rem 0 1rem;color:#fff;font-weight:300;text-transform:uppercase}
h1::after{content:"";display:block;width:3.4rem;height:3px;background:#e23a3e;margin:1.2rem 0 1.6rem}
h2{font-size:12px;margin:2.6rem 0 .9rem;letter-spacing:.22em;text-transform:uppercase;color:#9db2c6;font-weight:500;padding-top:1.1rem;border-top:1px solid rgba(226,58,62,.22)}
.page p,.page li,td,th{font-size:.95rem}.page a{color:#fff;text-decoration:underline;text-decoration-color:rgba(226,58,62,.7);text-underline-offset:3px}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:.7rem .6rem .7rem 0;border-bottom:1px solid rgba(255,255,255,.09);vertical-align:top}th{color:#9db2c6;font-weight:500;width:34%}
.page .src,.d{color:#9db2c6;font-size:12px;line-height:1.5}.page ul.src{list-style:none;padding:0;margin:.4rem 0 0}.page ul.src li{font-size:12px;color:#9db2c6}q{quotes:none}
td{overflow-wrap:anywhere}figure{margin:1.4rem 0}figure img{max-width:100%;height:auto}figcaption{color:#9db2c6;font-size:12px}
hr{border:0;border-top:1px solid rgba(255,255,255,.09);margin:3rem 0}"""
FIN = ('<script src="/js/fiches-bateaux.js"></script>'
       '<script src="/js/config.js"></script><script src="/js/favoris.js"></script>'
       '<script src="/js/favoris-ui.js"></script>\n</body></html>\n')

JS = r"""/* Écrit par scripts/fiches_bateaux.py : ne pas retoucher à la main. */
(function(){
  var MENU = __MENU__, OG = __OG__, WIKI = __WIKI__, RACINE = __RACINE__;
  var zone = document.getElementById('fiche'), bloc = document.getElementById('i18n');
  if(!zone || !bloc) return;
  var data = JSON.parse(bloc.textContent);
  var ld = document.getElementById('ld'), canon = document.querySelector('link[rel="canonical"]');
  function q(s){ return document.querySelector(s); }
  var metas = ['meta[name="description"]','meta[property="og:title"]','meta[property="og:description"]','meta[property="og:locale"]','meta[property="og:url"]'].map(q);
  var fr = {h: zone.innerHTML, t: document.title, d: metas[0].content, ld: ld.textContent, url: canon.href, z: {}};
  var srcs = {};
  zone.querySelectorAll('ul[data-s]').forEach(function(u){ srcs[u.getAttribute('data-s')] = u.cloneNode(true); });
  zone.querySelectorAll('[data-i]').forEach(function(x){ fr.z[x.getAttribute('data-i')] = x.innerHTML; });
  var liens = [].slice.call(document.querySelectorAll('.entete .nav a'));
  function mot(a){ return a.querySelector('span') || a; }
  liens.forEach(function(a){ a.setAttribute('data-fr', mot(a).textContent); });
  function barre(l){
    var m = MENU[l];
    liens.forEach(function(a){
      var k = (a.getAttribute('href') || '').replace(/^\//, '');
      if(k === 'boat-diagram.html') k = 'bateaux.html';
      mot(a).textContent = m && m[k] ? m[k] : a.getAttribute('data-fr');
    });
    [['.entete .nav','_pages','Toutes les pages du site'], ['#langue-sel','_langue','Langue du site'],
     ['.entete .marque','_accueil','Sailing More, retour à l’accueil']].forEach(function(c){
      var x = q(c[0]); if(x) x.setAttribute('aria-label', m ? m[c[1]] : c[2]);
    });
  }
  function pose(l){
    var d = l === 'fr' ? null : data[l];
    if(!d) l = 'fr';
    if(zone.hasAttribute('data-liste')){
      zone.querySelectorAll('[data-i]').forEach(function(x){ var k = x.getAttribute('data-i'); x.innerHTML = d ? d.z[k] : fr.z[k]; });
      zone.querySelectorAll('li .d').forEach(function(x){ x.textContent = l === 'en' ? x.textContent.replace(',', '.') : x.textContent.replace('.', ','); });
    } else {
      zone.innerHTML = d ? d.h : fr.h;
      zone.querySelectorAll('ul[data-s]').forEach(function(u){
        var s = srcs[u.getAttribute('data-s')]; if(!s) return;
        var c = s.cloneNode(true);
        if(d){
          c.querySelectorAll('q[data-fr]').forEach(function(x){ x.remove(); });
          c.querySelectorAll('.wk').forEach(function(x){ x.textContent = WIKI[l]; });
        }
        u.parentNode.replaceChild(c, u);
      });
    }
    var t = d ? d.t : fr.t, desc = d ? d.d : fr.d, url = d ? fr.url + '?lang=' + l : fr.url;
    document.documentElement.lang = l;
    document.title = t;
    metas[0].content = desc; metas[1].content = t; metas[2].content = desc; metas[3].content = OG[l]; metas[4].content = url;
    canon.href = url;
    var j = JSON.parse(fr.ld);
    if(d){
      j.inLanguage = l; j.name = t; j.url = url;
      var f = j.breadcrumb.itemListElement; if(f[1]) f[1].name = RACINE[l];
    }
    ld.textContent = JSON.stringify(j);
    barre(l);
    document.querySelectorAll('#langues button').forEach(function(b){ b.setAttribute('aria-pressed', String(b.getAttribute('data-lang') === l)); });
  }
  function courante(){ var l = window.smLangue ? window.smLangue() : 'fr'; return l === 'bzh' ? 'fr' : l; }
  document.querySelectorAll('#langues button').forEach(function(b){
    b.addEventListener('click', function(){
      var l = b.getAttribute('data-lang');
      if(window.smChoisirLangue) window.smChoisirLangue(l);
      /* l'adresse suit le choix : un ?lang= resté dans la barre reprendrait la main au rechargement */
      try{ var u = new URL(location.href); if(u.searchParams.get('lang')){ u.searchParams.set('lang', l); history.replaceState(null, '', u); } }catch(e){}
      pose(l);
    });
  });
  pose(courante());
})();
"""


def js_fiches() -> str:
    j = lambda x: json.dumps(x, ensure_ascii=False)
    return (JS.replace("__MENU__", j(I18N.MENU)).replace("__OG__", j(OG))
            .replace("__WIKI__", j({lg: I18N.UI[lg]["wiki"] for lg in LANGUES}))
            .replace("__RACINE__", j({lg: I18N.UI[lg]["s_h1"] for lg in LANGUES})))


_BARRE = ""


def barre() -> str:
    """La barre du site (site_blocks), liens rendus absolus car la page vit dans bateaux/ ; commentaires retirés."""
    global _BARRE
    if not _BARRE:
        h = site_blocks.barre_autonome("bateaux.html", LANGUES, auto=False)
        h = re.sub(r'\b(href|src)="(?!https?:|/|#|mailto:|data:)', r'\1="/', h)
        _BARRE = re.sub(r"/\*.*?\*/", "", h, flags=re.S)
    return _BARRE


def page(titre: str, desc: str, chemin: str, fil: list[tuple[str, str]], corps: str, trad: dict, liste: bool = False,
         objet: dict | None = None) -> str:
    url = f"{URL}/{chemin}"
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": titre, "url": url, "inLanguage": "fr",
          "dateModified": DATE,
          "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(fil)]}}
    if objet:
        ld["mainEntity"] = objet
    alt = "".join(f'<link rel="alternate" hreflang="{lg}" href="{url}{"" if lg == "fr" else "?lang=" + lg}">'
                  for lg in LANGUES if lg == "fr" or lg in trad)
    alt += f'<link rel="alternate" hreflang="x-default" href="{url}">'
    brut = json.dumps(trad, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return ('<!doctype html>\n<html lang="fr"><head><!--langue-debut-->' + site_blocks.script_langue() + '<!--langue-fin-->'
            '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{e(titre)}</title><link rel="canonical" href="{url}">{alt}\n<meta name="description" content="{e(desc)}">\n'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Sailing More">'
            f'<meta property="og:title" content="{e(titre)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:locale" content="fr_FR">\n'
            f'<meta property="og:image" content="{URL}/og-image.jpg"><meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="Sailing More">\n'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{URL}/og-image.jpg">\n'
            f'<link rel="icon" href="../favicon-32.png" sizes="32x32">\n'
            f'<script type="application/ld+json" id="ld">{json.dumps(ld, ensure_ascii=False)}</script>\n<style>{CSS}</style></head><body>'
            + barre() + f'<main class="page" id="fiche"{" data-liste" if liste else ""}>\n' + corps +
            '\n</main>\n<script type="application/json" id="i18n">' + brut + "</script>" + FIN)


def resume(b: dict, lg: str) -> str:
    r = [T(lg, "r_loa" if b.get("loa_m") else "r_coque", v=taille(b, lg))]
    if b.get("beam_m"):
        r.append(T(lg, "r_largeur", v=borne(b, "beam_m") + m(b["beam_m"], lg)))
    if b.get("deplacement_kg"):
        r.append(T(lg, "r_depl", v=borne(b, "deplacement_kg") + kg(b["deplacement_kg"], lg)))
    return ", ".join(r)


def corps_fiche(b: dict, tous: list[dict], lg: str) -> tuple[str, str, str]:
    """(titre, description, contenu de <main>) d'une fiche dans une langue."""
    nom = b["nom"]
    classe = b.get("origine") == "classe"
    titre = T(lg, "titre", nom=nom)
    if b.get("constructeur"):
        desc = T(lg, "desc", nom=nom, c=b["constructeur"], resume=resume(b, lg))
    else:
        desc = T(lg, "desc_classe", nom=nom, resume=resume(b, lg))
    dim = lambda x: f"{m(x, lg)} · {ft(x, lg)}"
    kilos = lambda x: kg(x, lg)
    aire = lambda x: m2(x, lg)
    releve = bool(b.get("origine"))     # fiche importée : on n'écrit que les cotes présentes
    unique = T(lg, "draft") + position(b, lg)
    deux = b.get("draft_min_m") and b.get("draft_max_m")
    constructeur = e(b["constructeur"]) if b.get("constructeur") else T(lg, "np_constructeur")
    if b.get("autres_constructeurs"):
        constructeur += f'<br><span class="d">{T(lg, "aussi")} : {e(", ".join(b["autres_constructeurs"]))}</span>'
    lignes = [(T(lg, "constructeur"), constructeur, "constructeur"),
              (T(lg, "architecte"), architecte(b, lg) if b.get("architecte") else None, "architecte")]
    for champ, cle, forme in (
            ("loa_m", "loa_m", dim), ("hull_length_m", "hull_length_m", dim), ("lwl_m", "lwl_m", dim),
            ("beam_m", "beam_long", dim), ("draft_min_m", "draft_min_m", dim), ("draft_max_m", "draft_max_m", dim),
            ("tirant_air_m", "tirant_air_m", dim), ("deplacement_kg", "deplacement_kg", kilos),
            ("poids_coque_kg", "poids_coque_kg", kilos), ("lest_kg", "lest_kg", kilos),
            ("voilure_m2", "voilure_m2", aire), ("voilure_pres_m2", "voilure_pres_m2", aire), ("gv_m2", "gv_m2", aire),
            ("genoese_m2", "genoese_m2", aire), ("spi_m2", "spi_m2", aire)):
        etiquette = unique if champ.startswith("draft_") and releve and not deux else T(lg, cle)
        lignes.append((etiquette, borne(b, champ) + forme(b[champ]) if b.get(champ) else None, champ))
    if b.get("production_debut"):
        lignes.append((T(lg, "annee" if releve else "production_debut"), str(b["production_debut"]), "production_debut"))
    if not releve:
        lignes.append((T(lg, "production_fin"), str(b["production_fin"]) if b.get("production_fin") else T(lg, "non_publie"), None))
    tab = "".join(f'<tr><th scope="row">{k}</th>{cellule(b, c, v, lg) if c else f"<td>{v}</td>"}</tr>' for k, v, c in lignes if v)
    div = ""
    if b.get("divergences"):
        div = f'<h2>{T(lg, "h_ecarts")}</h2><ul>' + "".join(f"<li>{e(ecart(x, lg))}</li>" for x in b["divergences"]) + "</ul>"
    ims = ""
    for i in images_valides(b):
        lic = e(i.get("licence_detail") or i["licence"])
        if i.get("licence_url"):
            lic = f'<a href="{e(i["licence_url"])}" rel="nofollow noopener">{lic}</a>'
        ims += (f'<figure><img src="../{e(i["fichier"])}" alt="{e(nom)}" loading="lazy">'
                f'<figcaption>{e(i["auteur"])}, {lic} — <a href="{e(i["url_source"])}" rel="nofollow noopener">{T(lg, "source")}</a>, {e(i["date"])}</figcaption></figure>')
    corps = texte(b, lg)
    # maillage de fin de page : MAILLAGE bateaux, quel que soit le nombre de liens du texte
    ecart_m = lambda x: (abs(x["taille_m"] - b["taille_m"]), x["slug"])
    meme = [] if not b.get("constructeur") else sorted(
        (x for x in tous if x["constructeur"] == b["constructeur"] and x["slug"] != b["slug"]), key=ecart_m)[:MEME_CHANTIER]
    pris = {x["slug"] for x in meme} | {b["slug"]}
    # un chantier sans assez de modèles est complété par les tailles voisines
    voisins = sorted((x for x in tous if x["slug"] not in pris), key=ecart_m)[:MAILLAGE - len(meme)]
    def li(x): return f'<li><a href="{x["slug"]}.html">{e(x["nom"])}</a> <span class="d">{taille(x, lg)}</span></li>'
    suite = ""
    if meme:
        suite += f'<h2>{T(lg, "h_meme")}</h2><ul>' + "".join(li(x) for x in meme) + "</ul>"
    if voisins:
        suite += f'<h2>{T(lg, "h_voisins")}</h2><ul>' + "".join(li(x) for x in voisins) + "</ul>"
    fiab = T(lg, "fiab", c=T(lg, b.get("confiance") or "moyenne"))
    if b.get("origine") == "chantier":
        fiab += T(lg, "fiab_chantier")
    elif classe:
        fiab += T(lg, "fiab_classe")
    elif releve:
        fiab += T(lg, "fiab_autre" if b.get("origine") == "wikipedia-autre" else "fiab_wiki")
    mentions = "../mentions-legales.html" if lg == "fr" else f"/mentions-legales.html?lang={lg}"
    h = (f'<a class="retour" href="./">{T(lg, "retour")}</a>\n<h1>{e(nom)}</h1>\n{corps}{ims}\n'
         f'<h2>{T(lg, "h_cotes")}</h2><table>{tab}</table>{div}'
         f'<p class="src">{fiab}</p>{suite}\n'
         f'<hr><p class="src">{T(lg, "pied", d=e(b.get("releve_le", "2026-11-23")))} · '
         f'<a href="{mentions}">{T(lg, "mentions")}</a></p>')
    return titre, desc, h


SANS_TRADUCTION: list[str] = []


def fiche(b: dict, tous: list[dict]) -> str:
    titre, desc, corps = corps_fiche(b, tous, "fr")
    trad = {}
    for lg in LANGUES:
        if lg == "fr":
            continue
        try:
            t, d, h = corps_fiche(b, tous, lg)
            trad[lg] = {"t": t, "d": d, "h": h}
        except KeyError as manque:
            SANS_TRADUCTION.append(f"{b['slug']} [{lg}] : {manque}")
    chemin = f"bateaux/{b['slug']}.html"
    return page(titre, desc, chemin, [("SailingMore", f"{URL}/"), ("Fiches bateaux", f"{URL}/bateaux/"), (b["nom"], f"{URL}/{chemin}")],
                corps, trad, objet=jsonld.bateau(b, f"{URL}/{chemin}", images_valides(b)))


# clés de données -> mots du lecteur (« draft » : clé de l'encadré Wikipédia, dans les valeurs écartées)
CHAMPS = {"production_fin": "production_fin"}
ECARTEE = re.compile(r"^Valeur écartée \((\w+) = ([^)]*)\) : (.*?)(?:\s*Ligne de la source : .*)?$", re.S)
RAISONS = (("incohérente avec la longueur hors-tout", "longueur"), ("tirant d’eau hors", "tirant"), ("déplacement hors", "depl"),
           ("lest trop proche", "lest"), ("tirant d’air hors", "air"), ("surface hors", "surface"), ("grand-voile plus grande", "gv"))
MENTIONS = (("meme", re.compile(r"^La même fiche du chantier donne aussi « (?P<q>.*) »\.$")),
            ("bout", re.compile(r"^La longueur hors-tout publiée par le chantier comprend le bout-dehors\.$")),
            ("mk", re.compile(r"^La longueur de coque retenue est celle du Mk I ; le chantier donne aussi « (?P<q>.*) »\.$")),
            ("autre", re.compile(r"^Le chantier publie une autre valeur de longueur de coque : « (?P<q>.*) » \((?P<u>\S+), consulté le (?P<d>[\d-]+)\)\.$")))


def ecart(x, lg: str = "fr") -> str:
    """Une divergence en clair : ni clé de données, ni JSON, ni code wiki brut. KeyError si non traduite."""
    if isinstance(x, str):
        r = ECARTEE.match(x)
        if r:
            champ, valeur, raison = r.groups()
            unite = {"m2": " m²", "kg": " kg"}.get(champ.rsplit("_", 1)[-1], " m")
            if lg != "en":
                valeur = valeur.replace(".", ",")
            raison = raison.strip().rstrip(".")
            if lg == "fr":
                raison = re.sub(r"(\d)\.(\d)", r"\1,\2", raison)
                return f'{T(lg, champ)}, valeur écartée ({valeur}{unite}) : {raison}.'
            code = next((c for debut, c in RAISONS if raison.startswith(debut)), None)
            motif = I18N.MOTIFS[lg]
            v = re.search(r"de ([\d.]+) m", raison)
            return motif["ecartee"].format(champ=T(lg, champ), v=valeur + unite,
                                           r=motif[code].format(v=nb(float(v.group(1)), 2, lg) if v else ""))
        texte_fr = x
    else:
        champ = x.get("champ", "")
        nom_champ = I18N.UI["fr"].get(champ, champ)
        valeurs = " ; ".join(map(str, x.get("valeurs", [])))
        texte_fr = f'{nom_champ} : {valeurs}. {x.get("commentaire", "")}'.strip()
    if lg == "fr":
        return texte_fr
    for code, motif_re in MENTIONS:
        r = motif_re.match(texte_fr)
        if r:
            return I18N.MOTIFS[lg][code].format(**r.groupdict())
    empreinte = ALIAS.get(texte_fr) or hashlib.sha1(texte_fr.encode()).hexdigest()[:8]
    return NOTES[empreinte][("en", "de", "it", "es", "pt").index(lg)]


def sommaire(pub: list[dict]) -> str:
    classes = sorted((x for x in pub if est_classe(x)), key=lambda x: (x["taille_m"], x["nom"]))
    autres = [x for x in pub if not est_classe(x)]
    chantiers = sorted({x["constructeur"] for x in autres}, key=lambda c: (c.casefold(), c))
    ancre = {c: f"c{i}" for i, c in enumerate(chantiers)}
    gros = [c for c in chantiers if sum(x["constructeur"] == c for x in autres) >= 10]
    liens = " · ".join(f'<a href="#{ancre[c]}">{e(c)}</a>' for c in gros)
    li = lambda g: "<ul>" + "".join(
        f'<li><a href="{x["slug"]}.html">{e(x["nom"])}</a> <span class="d">{taille(x, "fr")}</span></li>' for x in g) + "</ul>"

    def zones(lg):
        retour = "../bateaux.html" if lg == "fr" else f"/bateaux.html?lang={lg}"
        return {"retour": f'<a class="retour" href="{retour}">{T(lg, "s_retour")}</a>', "h1": T(lg, "s_h1"),
                "chapo": T(lg, "s_chapo", n=len(pub), a=vers(lg, "lexique", T(lg, "l_lexique")), b=vers(lg, "cours", T(lg, "l_cours"))),
                "chefs": f'{T(lg, "s_chefs")} : {liens}', "classes": T(lg, "h_classes")}
    z = zones("fr")
    out = [f'<div data-i="retour">{z["retour"]}</div>\n<h1 data-i="h1">{z["h1"]}</h1>\n<p data-i="chapo">{z["chapo"]}</p>\n'
           f'<p class="d" data-i="chefs">{z["chefs"]}</p>\n'
           '<p><a href="../comparatif-bateaux.html">Comparatif des bateaux du cours</a> (prix neuf et prix d\'occasion)</p>\n'
           '<p class="d">Et ensuite : <a href="../questionnaire-bateau.html">un questionnaire pour trouver son bateau</a>, '
           'puis <a href="../comparatif-bateaux.html">un comparatif</a>, et un <a href="../comparatif-bateaux.html#guide">guide d\'achat — neuf et occasion</a>.</p>']
    if classes:
        out.append(f'<h2 id="classes" data-i="classes">{z["classes"]}</h2>' + li(classes))
    for ch in chantiers:
        g = sorted((x for x in autres if x["constructeur"] == ch), key=lambda x: (x["taille_m"], x["nom"]))
        out.append(f'<h2 id="{ancre[ch]}">{e(ch)}</h2>' + li(g))
    trad = {lg: {"t": T(lg, "s_titre"), "d": T(lg, "s_desc", n=len(pub)), "z": zones(lg)} for lg in LANGUES if lg != "fr"}
    return page(T("fr", "s_titre"), T("fr", "s_desc", n=len(pub)), "bateaux/",
                [("SailingMore", f"{URL}/"), ("Fiches bateaux", f"{URL}/bateaux/")], "".join(out), trad, liste=True)


def sitemap(pub: list[dict]) -> str:
    def une(b):
        u = f"{URL}/bateaux/{b['slug']}.html"
        page_ = (SITE / "bateaux" / f"{b['slug']}.html").read_text(encoding="utf-8")
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{lg}" href="{u}{"" if lg == "fr" else "?lang=" + lg}"/>'
                      for lg in LANGUES if f'hreflang="{lg}"' in page_)
        return f"  <url><loc>{u}</loc><lastmod>{DATE}</lastmod>{alt}</url>\n"
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "".join(une(b) for b in pub) + "</urlset>\n")


# ───────────────────────────────────────────────────────── lien retour : lexique et cours
def _li(b: dict, prefixe: str, fait: str) -> str:
    return f'<a href="{prefixe}bateaux/{b["slug"]}.html">{e(b["nom"])}</a> ({fait})'


def retours(pub: list[dict]) -> dict[str, str]:
    """chemin relatif (site/) -> phrase. Les fiches choisies illustrent le terme par une cote réelle, jamais au hasard."""
    ext = lambda cle, rev=False: sorted(pub, key=cle, reverse=rev)
    lo_t, hi_t = ext(lambda x: x["draft_min_m"])[0], ext(lambda x: x.get("draft_max_m") or x["draft_min_m"], True)[0]
    lo_d, hi_d = ext(lambda x: x["deplacement_kg"])[0], ext(lambda x: x["deplacement_kg"], True)[0]
    deux = [x for x in pub if x.get("draft_max_m") and x["draft_max_m"] - x["draft_min_m"] > 0.004]
    lq = sorted(deux, key=lambda x: x["draft_max_m"] - x["draft_min_m"], reverse=True)[0] if deux else None
    lx = ext(lambda x: kg_par_m(x))
    cr = [x for x in pub if x["slug"] not in COURSE]
    co = [x for x in pub if x["slug"] in COURSE]
    def p(t, *items, pre="../"): return f'<p class="fiches-bateaux">{t} ' + " ; ".join(items) + ".</p>"
    R = {}
    for pre, base in (("../", "lexique/"), ("", "")):
        pass
    L = lambda k, t, *it: R.__setitem__(LEX[k], p(t, *it))
    L("tirant", "Sur nos fiches bateaux :", _li(lo_t, "../", f"tirant d’eau mini {m(lo_t['draft_min_m'])}"),
      _li(hi_t, "../", f"jusqu’à {m(hi_t.get('draft_max_m') or hi_t['draft_min_m'])}"))
    L("deplacement", "Sur nos fiches bateaux :", _li(lo_d, "../", kg(lo_d["deplacement_kg"])), _li(hi_d, "../", kg(hi_d["deplacement_kg"])))
    if lq:
        L("quille", "Sur nos fiches bateaux, un modèle à quille au choix :", _li(lq, "../", f"{m(lq['draft_min_m'])} ou {m(lq['draft_max_m'])}"))
    L("lest", "Sur nos fiches bateaux :", _li(lx[0], "../", f"{kg_par_m(lx[0])} kg par mètre"), _li(lx[-1], "../", f"{kg_par_m(lx[-1])} kg par mètre"))
    L("stabilite", "Sur nos fiches bateaux :", _li(lx[0], "../", f"{kg_par_m(lx[0])} kg par mètre"), _li(lx[-1], "../", f"{kg_par_m(lx[-1])} kg par mètre"))
    if cr:
        L("croisiere", "Sur nos fiches bateaux :", _li(cr[0], "../", m(cr[0]["loa_m"])), _li(cr[-1], "../", m(cr[-1]["loa_m"])))
    if co:
        L("course", "Sur nos fiches bateaux :", _li(co[0], "../", m(co[0]["loa_m"])), _li(co[-1], "../", m(co[-1]["loa_m"])))
    if co:
        R[C_REGLER] = p("Des bateaux qui se règlent à la régate, sur nos fiches :", _li(co[0], "", m(co[0]["loa_m"])), _li(co[-1], "", m(co[-1]["loa_m"])))
    R[C_BATEAU] = p("Quille, lest et déplacement en chiffres, sur nos fiches :", _li(lo_d, "", kg(lo_d["deplacement_kg"])), _li(hi_d, "", kg(hi_d["deplacement_kg"])))
    R[C_METEO] = p("Le même vent ne pèse pas pareil sur un bateau léger et sur un lourd, sur nos fiches :",
                   _li(lx[0], "", f"{kg_par_m(lx[0])} kg par mètre"), _li(lx[-1], "", f"{kg_par_m(lx[-1])} kg par mètre"))
    return R


def poser_retours(pub: list[dict], site: Path) -> int:
    n = 0
    for chemin, bloc in retours(pub).items():
        f = site / chemin
        if not f.exists():
            continue
        src = f.read_text(encoding="utf-8")
        src = MARQUE.sub("", src)
        marque = f"<!--fiches-bateaux-->{bloc}<!--/fiches-bateaux-->"
        if chemin.startswith("lexique/"):
            if "</main>" not in src:
                continue
            nouveau = src.replace("</main>", marque + "</main>", 1)
        else:
            cle = '<nav class="cours-nav"'
            if cle not in src:
                continue
            nouveau = src.replace(cle, marque + cle, 1)
        f.write_text(nouveau, encoding="utf-8")
        n += 1
    return n


ENTREE = {"fr": "Fiches bateaux : cotes et dimensions de {n} voiliers",
          "en": "Boat data sheets: dimensions of {n} sailing boats",
          "de": "Bootsdatenblätter: Maße von {n} Segelbooten",
          "it": "Schede barche: misure di {n} barche a vela",
          "es": "Fichas de barcos: medidas de {n} veleros",
          "pt": "Fichas de barcos: medidas de {n} veleiros"}


def poser_entree(n: int, site: Path) -> bool:
    """Lien depuis bateaux.html vers le sommaire (bloc balisé, idempotent ; la page change de langue par <html lang>)."""
    f = site / "bateaux.html"
    if not f.exists():
        return False
    src = MARQUE.sub("", f.read_text(encoding="utf-8"))
    css = ".fb-lien [data-l]{display:none}" + ",".join(f'html[lang="{k}"] .fb-lien [data-l="{k}"]' for k in ENTREE) + "{display:inline}"
    spans = "".join(f'<span data-l="{k}">{t.format(n=n)}</span>' for k, t in ENTREE.items())
    marque = f'<!--fiches-bateaux--><style>{css}</style><p class="fb-lien"><a href="bateaux/">{spans}</a></p><!--/fiches-bateaux-->'
    # la balise peut porter d'autres attributs avant l'id (passe d'accessibilité)
    debut = re.search(r'<main\b[^>]*\bid="bateaux"', src)
    if not debut:
        return False
    f.write_text(src[:debut.start()] + marque + src[debut.start():], encoding="utf-8")
    return True


# ───────────────────────────────────────────────────────── point d'entrée
def ecrire_page(site: Path = SITE) -> str:
    global SITE
    SITE = site
    pub, att = charger()
    dossier = site / "bateaux"
    dossier.mkdir(exist_ok=True)
    SANS_TRADUCTION.clear()
    (site / "js").mkdir(exist_ok=True)
    (site / "js" / "fiches-bateaux.js").write_text(js_fiches(), encoding="utf-8")
    for b in pub:
        (dossier / f"{b['slug']}.html").write_text(fiche(b, pub), encoding="utf-8")
    (dossier / "index.html").write_text(sommaire(pub), encoding="utf-8")
    (site / "sitemap-bateaux.xml").write_text(sitemap(pub), encoding="utf-8")
    (site / "bateaux-file-attente.json").write_text(json.dumps(
        [{"slug": b["slug"], "nom": b["nom"], "raison": b["raison_file_attente"]} for b in att], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # les liens retour du lexique et du cours restent sur la sélection relevée à la main
    r = poser_retours([b for b in pub if not b.get("origine")], site)
    if not poser_entree(len(pub), site):
        print("ATTENTION : lien vers les fiches non posé dans bateaux.html", file=sys.stderr)
    for ligne in SANS_TRADUCTION[:40]:
        print("SANS TRADUCTION :", ligne, file=sys.stderr)
    return f"{len(SANS_TRADUCTION)} langue(s) de fiche non publiée(s), {len(pub)} fiches publiées,{len(att)} en file d’attente, {r} pages lexique/cours avec lien retour"


if __name__ == "__main__":
    print(ecrire_page())
    sys.exit(0)
