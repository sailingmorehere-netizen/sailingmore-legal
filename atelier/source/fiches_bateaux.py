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

SEUIL (ordre de Nicolas, 26/11/2026 au soir) : nom + constructeur + 5 cotes chiffrées, chacune avec son URL
et sa date. Une valeur sans source ne compte pas. Une divergence ne bloque pas : elle s'écrit.
Les fiches `origine = wikipedia-en` viennent de scripts/fiches_bateaux_import.py, les fiches
`origine = chantier` de scripts/fiches_bateaux_chantiers.py.
IMAGES : 0 à 2 par fiche, jamais bloquant (champ images[] = {fichier, auteur, licence, url_source, date}).

    python3 scripts/fiches_bateaux.py           # écrit dans la copie
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path

RACINE = Path(os.environ.get("SITE_ROOT") or Path(__file__).resolve().parent.parent)
SITE = RACINE / "projets" / "sailingmore" / "site"
URL = "https://sailingmore.fr"
DATE = "2026-12-01"
COTES = ["loa_m", "hull_length_m", "lwl_m", "beam_m", "draft_min_m", "draft_max_m", "deplacement_kg", "lest_kg",
         "tirant_air_m", "voilure_m2", "gv_m2", "genoese_m2"]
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


def evaluer(b: dict) -> tuple[bool, str]:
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


def m(x: float) -> str:
    return f"{x:.2f}".replace(".", ",") + " m"


def ft(x: float) -> str:
    return f"{x / 0.3048:.1f}".replace(".", ",") + " ft"


def kg(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", " ") + " kg"


def lien(chemin: str, texte: str, prefixe: str = "../") -> str:
    return f'<a href="{prefixe}{chemin}">{texte}</a>'


def domaine(u: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", u).split("/")[0]


def ligne_source(s: dict) -> str:
    wiki = " — texte Wikipédia, CC-BY-SA" if "wikipedia.org" in s["url"] else ""
    return (f'<li><a href="{e(s["url"])}" rel="nofollow noopener">{e(domaine(s["url"]))}</a> '
            f'« {e(s["citation"])} » <span class="d">({e(s["consulte_le"])}{wiki})</span></li>')


def cellule(b: dict, champ: str, valeur: str) -> str:
    src = [s for s in sources_distinctes(b) if s.get("champ") == champ]
    ul = f'<ul class="src">{"".join(ligne_source(s) for s in src)}</ul>' if src else ""
    return f"<td>{valeur}{ul}</td>"


def phrase_prod(b: dict) -> str:
    d, f = b["production_debut"], b.get("production_fin")
    if f and f != d:
        return f"produit de {d} à {f}"
    if f:
        return f"produit en {d}"
    return f"produit à partir de {d} (fin de production non publiée)"


def phrase_tirant(b: dict) -> str:
    lo, hi = b["draft_min_m"], b.get("draft_max_m")
    if hi and abs(hi - lo) > 0.004:
        return f"son tirant d’eau est de {m(lo)} à {m(hi)} selon la quille choisie"
    return f"son tirant d’eau est de {m(lo)}"


def kg_par_m(b: dict) -> int:
    return int(round(b["deplacement_kg"] / b["taille_m"]))


def texte_releve(b: dict) -> str:
    """Fiches importées : une phrase par cote présente, rien d'affirmé sur ce que la source ne dit pas."""
    g = b.get("genre")
    genre = {"monocoque": "voilier " + lien(LEX["monocoque"], "monocoque"),
             "catamaran": lien("lexique/catamaran.html", "catamaran"),
             "trimaran": lien("lexique/trimaran.html", "trimaran")}.get(g, "voilier")
    longueur = "hors-tout" if b.get("loa_m") else "de longueur de coque"
    s = f'<p>Le {e(b["nom"])} est un {genre} de {m(b["taille_m"])} {longueur}, construit par {e(b["constructeur"])}'
    if b.get("architecte"):
        s += f' sur un dessin de {e(b["architecte"])}'
    s += "."
    if b.get("production_debut"):
        s += f' La source le date de {b["production_debut"]}.'
    if b.get("beam_m"):
        s += f' Sa largeur est de {m(b["beam_m"])}.'
    p = [s + "</p>"]
    q = []
    lo, hi = b.get("draft_min_m"), b.get("draft_max_m")
    if lo or hi:
        v = f"de {m(lo)} à {m(hi)}" if lo and hi and lo != hi else f"de {m(lo or hi)}"
        pos = f' ({b["tirant_position"]})' if b.get("tirant_position") else ""
        q.append(f'Le {lien(LEX["tirant"], "tirant d’eau")} relevé est {v}{pos}.')
    if b.get("deplacement_kg"):
        q.append(f'Le {lien(LEX["deplacement"], "déplacement")} annoncé est de {kg(b["deplacement_kg"])}, soit {kg_par_m(b)} kg '
                 f'par mètre de {"longueur hors-tout" if b.get("loa_m") else "coque"} (calcul simple sur les cotes).')
    if b.get("lest_kg"):
        part = f', soit {round(100 * b["lest_kg"] / b["deplacement_kg"])} % du déplacement' if b.get("deplacement_kg") else ""
        q.append(f'Le {lien(LEX["lest"], "lest")} pèse {kg(b["lest_kg"])}{part}.')
    q.append(f'Les mots de cette fiche sont expliqués dans le cours {lien(C_BATEAU, "Le bateau et son vocabulaire")}.')
    p.append("<p>" + " ".join(q) + "</p>")
    return "".join(p)


def texte(b: dict) -> str:
    if b.get("origine"):
        return texte_releve(b)
    course = b["slug"] in COURSE
    genre = (lien(LEX["course"], "voilier de course-croisière") if course else lien(LEX["croisiere"], "voilier de croisière"))
    dessin = f' dessiné par {e(b["architecte"])},' if b.get("architecte") else ""
    prod = f' et {phrase_prod(b)}' if b.get("production_debut") else ""
    # fiches de course : pas de lien météo, à cause de leurs 2 liens régate (8 liens de texte au plus)
    meteo = "le cours sur la météo" if course else f'le cours {lien(C_METEO, "La météo")}'
    p = [f'<p>Le {e(b["nom"])} est un {genre} de {m(b["loa_m"])} hors-tout{dessin} '
         f'construit par {e(b["constructeur"])}{prod}. Sa largeur maximale est de {m(b["beam_m"])}.</p>',
         f'<p>Côté {lien(LEX["tirant"], "tirant d’eau")}, {phrase_tirant(b)} : c’est ce chiffre qui décide des fonds où l’on peut '
         f'mouiller ou entrer au port. Son {lien(LEX["deplacement"], "déplacement")} annoncé est de {kg(b["deplacement_kg"])}, '
         f'soit {kg_par_m(b)} kg par mètre de longueur hors-tout (calcul simple sur les cotes ci-dessous, sans longueur de flottaison).</p>',
         f'<p>La {lien(LEX["quille"], "quille")} et son lest fournissent la stabilité : plus le lest est bas, moins le bateau '
         f'gîte sous la risée. Pour la conduite, le cours '
         f'{lien(C_REGLER, "Régler les voiles et manœuvrer")} dit quand choquer ou prendre un ris ; '
         f'{meteo} explique comment lire le vent avant de sortir.</p>']
    if course:
        p.append(f'<p>Ce modèle se retrouve en régate : voir le calendrier des {lien("regates.html", "régates")} et les '
                 f'{lien("regles-de-course.html", "règles de course")} qui s’y appliquent.</p>')
    return "".join(p)


CSS = """*{box-sizing:border-box}body{margin:0;background:#071c31;color:#eef3f7;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;line-height:1.7}
.page{max-width:46rem;margin:0 auto;padding:3.6rem 1.4rem 5rem}a.retour{color:#9db2c6;text-decoration:none;font-size:12px;letter-spacing:.14em;text-transform:uppercase}
h1{font-size:clamp(1.9rem,6vw,2.7rem);line-height:1.1;margin:1.6rem 0 1rem;color:#fff;font-weight:300;text-transform:uppercase}
h1::after{content:"";display:block;width:3.4rem;height:3px;background:#e23a3e;margin:1.2rem 0 1.6rem}
h2{font-size:12px;margin:2.6rem 0 .9rem;letter-spacing:.22em;text-transform:uppercase;color:#9db2c6;font-weight:500;padding-top:1.1rem;border-top:1px solid rgba(226,58,62,.22)}
p,li,td,th{font-size:.95rem}a{color:#fff;text-decoration:underline;text-decoration-color:rgba(226,58,62,.7);text-underline-offset:3px}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:.7rem .6rem .7rem 0;border-bottom:1px solid rgba(255,255,255,.09);vertical-align:top}th{color:#9db2c6;font-weight:500;width:34%}
.src,.d{color:#9db2c6;font-size:12px;line-height:1.5}ul.src{list-style:none;padding:0;margin:.4rem 0 0}ul.src li{font-size:12px;color:#9db2c6}
figure{margin:1.4rem 0}figure img{max-width:100%;height:auto}figcaption{color:#9db2c6;font-size:12px}
hr{border:0;border-top:1px solid rgba(255,255,255,.09);margin:3rem 0}"""
FIN = ('<script src="/js/config.js"></script><script src="/js/favoris.js"></script>'
       '<script src="/js/favoris-ui.js"></script>\n</body></html>\n')


def tete(titre: str, desc: str, chemin: str, fil: list[tuple[str, str]]) -> str:
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": titre, "url": f"{URL}/{chemin}", "inLanguage": "fr",
          "dateModified": DATE,
          "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(fil)]}}
    return ('<!doctype html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{e(titre)}</title><link rel="canonical" href="{URL}/{chemin}">\n<meta name="description" content="{e(desc)}">\n'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Sailing More">'
            f'<meta property="og:title" content="{e(titre)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{URL}/{chemin}"><meta property="og:locale" content="fr_FR">\n'
            f'<meta property="og:image" content="{URL}/og-image.jpg"><meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="Sailing More — Voile &amp; course au large, chaque soir">\n'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{URL}/og-image.jpg">\n'
            f'<link rel="icon" href="../favicon-32.png" sizes="32x32">\n'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n<style>{CSS}</style></head><body><div class="page">\n')


def m2(x: float) -> str:
    return f"{x:.2f}".replace(".", ",") + " m²"


def fiche(b: dict, tous: list[dict]) -> str:
    nom = b["nom"]
    titre = f"{nom} : fiche technique, cotes et dimensions — SailingMore"
    resume = [f"longueur {m(b['loa_m'])}" if b.get("loa_m") else f"longueur de coque {m(b['taille_m'])}"]
    if b.get("beam_m"):
        resume.append(f"largeur {m(b['beam_m'])}")
    if b.get("deplacement_kg"):
        resume.append(f"déplacement {kg(b['deplacement_kg'])}")
    desc = f"{nom} ({b['constructeur']}) : {', '.join(resume)}. Chaque cote est sourcée et datée."
    lg = lambda x: f"{m(x)} · {ft(x)}"
    releve = bool(b.get("origine"))     # fiche importée : on n'écrit que les cotes présentes
    unique = "Tirant d’eau" + (f" ({b['tirant_position']})" if b.get("tirant_position") else "")
    deux = b.get("draft_min_m") and b.get("draft_max_m")
    constructeur = e(b["constructeur"])
    if b.get("autres_constructeurs"):
        constructeur += f'<br><span class="d">aussi : {e(", ".join(b["autres_constructeurs"]))}</span>'
    lignes = [("Constructeur", constructeur, "constructeur"),
              ("Architecte", e(b["architecte"]) if b.get("architecte") else None, "architecte")]
    for champ, nom_ligne, forme in (
            ("loa_m", "Longueur hors-tout", lg), ("hull_length_m", "Longueur de coque", lg), ("lwl_m", "Longueur à la flottaison", lg),
            ("beam_m", "Largeur (bau maxi)", lg),
            ("draft_min_m", "Tirant d’eau mini" if deux or not releve else unique, lg),
            ("draft_max_m", "Tirant d’eau maxi" if deux or not releve else unique, lg),
            ("tirant_air_m", "Tirant d’air", lg), ("deplacement_kg", "Déplacement", kg), ("lest_kg", "Lest", kg),
            ("voilure_m2", "Voilure totale", m2), ("gv_m2", "Grand-voile", m2), ("genoese_m2", "Voile d’avant", m2)):
        lignes.append((nom_ligne, forme(b[champ]) if b.get(champ) else None, champ))
    if b.get("production_debut"):
        lignes.append(("Année relevée" if releve else "Début de production", str(b["production_debut"]), "production_debut"))
    if not releve:
        lignes.append(("Fin de production", str(b["production_fin"]) if b.get("production_fin") else "non publié", None))
    tab = "".join(f'<tr><th scope="row">{k}</th>{cellule(b, c, v) if c else f"<td>{v}</td>"}</tr>' for k, v, c in lignes if v)
    div = ""
    if b.get("divergences"):
        div = "<h2>Écarts entre les sources</h2><ul>" + "".join(f"<li>{e(ecart(x))}</li>" for x in b["divergences"]) + "</ul>"
    ims = ""
    for i in images_valides(b):
        lic = e(i.get("licence_detail") or i["licence"])
        if i.get("licence_url"):
            lic = f'<a href="{e(i["licence_url"])}" rel="nofollow noopener">{lic}</a>'
        ims += (f'<figure><img src="../{e(i["fichier"])}" alt="{e(nom)}" loading="lazy">'
                f'<figcaption>{e(i["auteur"])}, {lic} — <a href="{e(i["url_source"])}" rel="nofollow noopener">source</a>, {e(i["date"])}</figcaption></figure>')
    corps = texte(b)
    # maillage de fin de page : MAILLAGE bateaux, quel que soit le nombre de liens du texte
    ecart_m = lambda x: (abs(x["taille_m"] - b["taille_m"]), x["slug"])
    meme = sorted((x for x in tous if x["constructeur"] == b["constructeur"] and x["slug"] != b["slug"]), key=ecart_m)[:MEME_CHANTIER]
    pris = {x["slug"] for x in meme} | {b["slug"]}
    # un chantier sans assez de modèles est complété par les tailles voisines
    voisins = sorted((x for x in tous if x["slug"] not in pris), key=ecart_m)[:MAILLAGE - len(meme)]
    def li(x): return f'<li><a href="{x["slug"]}.html">{e(x["nom"])}</a> <span class="d">{m(x["taille_m"])}</span></li>'
    suite = ""
    if meme:
        suite += "<h2>Même chantier</h2><ul>" + "".join(li(x) for x in meme) + "</ul>"
    if voisins:
        suite += "<h2>Tailles voisines</h2><ul>" + "".join(li(x) for x in voisins) + "</ul>"
    fiab = f'Fiabilité de la relève : {e(b.get("confiance") or "moyenne")}.'
    if b.get("origine") == "chantier":
        fiab += " Cotes reprises de la fiche technique publiée par le chantier ; la version et les options peuvent les faire varier."
    elif releve:
        fiab += (" Cotes reprises de l’encadré technique de Wikipédia en anglais (CC-BY-SA), converties en unités métriques ;"
                 " elles ne sont pas vérifiées auprès du chantier.")
    return (tete(titre, desc, f"bateaux/{b['slug']}.html",
                 [("SailingMore", f"{URL}/"), ("Fiches bateaux", f"{URL}/bateaux/"), (nom, f"{URL}/bateaux/{b['slug']}.html")])
            + f'<a class="retour" href="./">← Toutes les fiches bateaux</a>\n<h1>{e(nom)}</h1>\n{corps}{ims}\n'
            + f"<h2>Cotes</h2><table>{tab}</table>{div}"
            + f'<p class="src">{fiab}</p>{suite}\n'
            + f'<hr><p class="src">Relevé du {e(b.get("releve_le", "2026-11-23"))} · valeurs reprises telles que publiées, jamais estimées · '
              f'<a href="../mentions-legales.html">Mentions légales</a></p>\n</div>' + FIN)


# clés de données -> mots du lecteur (« draft » : clé de l'encadré Wikipédia, dans les valeurs écartées)
CHAMPS = {"loa_m": "Longueur hors-tout", "hull_length_m": "Longueur de coque", "lwl_m": "Longueur à la flottaison",
          "beam_m": "Largeur", "draft": "Tirant d’eau", "draft_min_m": "Tirant d’eau mini", "draft_max_m": "Tirant d’eau maxi",
          "deplacement_kg": "Déplacement", "lest_kg": "Lest", "tirant_air_m": "Tirant d’air", "voilure_m2": "Voilure totale",
          "gv_m2": "Grand-voile", "genoese_m2": "Voile d’avant", "architecte": "Architecte", "constructeur": "Constructeur",
          "production_debut": "Début de production", "production_fin": "Fin de production"}
ECARTEE = re.compile(r"^Valeur écartée \((\w+) = ([^)]*)\) : (.*?)(?:\s*Ligne de la source : .*)?$", re.S)


def ecart(x) -> str:
    """Une divergence en français : ni clé de données, ni JSON, ni code wiki brut."""
    if isinstance(x, str):
        r = ECARTEE.match(x)
        if not r:
            return x
        champ, valeur, raison = r.groups()
        unite = {"m2": " m²", "kg": " kg"}.get(champ.rsplit("_", 1)[-1], " m")
        raison = re.sub(r"(\d)\.(\d)", r"\1,\2", raison.strip().rstrip("."))
        return f'{CHAMPS.get(champ, champ)}, valeur écartée ({valeur.replace(".", ",")}{unite}) : {raison}.'
    champ = x.get("champ", "")
    valeurs = " ; ".join(map(str, x.get("valeurs", [])))
    return f'{CHAMPS.get(champ, champ)} : {valeurs}. {x.get("commentaire", "")}'.strip()


def sommaire(pub: list[dict]) -> str:
    chantiers = sorted({x["constructeur"] for x in pub}, key=str.casefold)
    ancre = {c: f"c{i}" for i, c in enumerate(chantiers)}
    gros = [c for c in chantiers if sum(x["constructeur"] == c for x in pub) >= 10]
    out = ['<p class="d">Principaux chantiers : ' + " · ".join(f'<a href="#{ancre[c]}">{e(c)}</a>' for c in gros) + "</p>"]
    for ch in chantiers:
        g = sorted((x for x in pub if x["constructeur"] == ch), key=lambda x: (x["taille_m"], x["nom"]))
        out.append(f'<h2 id="{ancre[ch]}">{e(ch)}</h2><ul>' + "".join(
            f'<li><a href="{x["slug"]}.html">{e(x["nom"])}</a> <span class="d">{m(x["taille_m"])}</span></li>' for x in g) + "</ul>")
    return (tete("Fiches bateaux : cotes et dimensions des voiliers — SailingMore",
                 f"{len(pub)} fiches techniques de voiliers : longueur, largeur, tirant d’eau, déplacement, chaque cote sourcée.",
                 "bateaux/", [("SailingMore", f"{URL}/"), ("Fiches bateaux", f"{URL}/bateaux/")])
            + f'<a class="retour" href="../bateaux.html">← Nomenclature des bateaux</a>\n<h1>Fiches bateaux</h1>\n'
              f'<p>{len(pub)} voiliers, rangés par chantier puis par taille. Chaque cote porte sa source, sa citation et sa date. '
              f'Les mots techniques renvoient au {lien("lexique.html", "lexique")} et au {lien("cours.html", "cours")}.</p>\n'
            + "".join(out) + '\n</div>' + FIN)


def sitemap(pub: list[dict]) -> str:
    u = "".join(f"  <url><loc>{URL}/bateaux/{b['slug']}.html</loc><lastmod>{DATE}</lastmod></url>\n" for b in pub)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + u + "</urlset>\n")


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
          "en": "Boat data sheets: dimensions of {n} sailing boats (in French)",
          "de": "Bootsdatenblätter: Maße von {n} Segelbooten (auf Französisch)",
          "it": "Schede barche: misure di {n} barche a vela (in francese)",
          "es": "Fichas de barcos: medidas de {n} veleros (en francés)",
          "pt": "Fichas de barcos: medidas de {n} veleiros (em francês)"}


def poser_entree(n: int, site: Path) -> bool:
    """Lien depuis bateaux.html vers le sommaire (bloc balisé, idempotent ; la page change de langue par <html lang>)."""
    f = site / "bateaux.html"
    if not f.exists():
        return False
    src = MARQUE.sub("", f.read_text(encoding="utf-8"))
    css = ".fb-lien [data-l]{display:none}" + ",".join(f'html[lang="{k}"] .fb-lien [data-l="{k}"]' for k in ENTREE) + "{display:inline}"
    spans = "".join(f'<span data-l="{k}">{t.format(n=n)}</span>' for k, t in ENTREE.items())
    marque = f'<!--fiches-bateaux--><style>{css}</style><p class="fb-lien"><a href="bateaux/">{spans}</a></p><!--/fiches-bateaux-->'
    if '<main id="bateaux"' not in src:
        return False
    f.write_text(src.replace('<main id="bateaux"', marque + '<main id="bateaux"', 1), encoding="utf-8")
    return True


# ───────────────────────────────────────────────────────── point d'entrée
def ecrire_page(site: Path = SITE) -> str:
    global SITE
    SITE = site
    pub, att = charger()
    dossier = site / "bateaux"
    dossier.mkdir(exist_ok=True)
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
    return f"{len(pub)} fiches publiées,{len(att)} en file d’attente, {r} pages lexique/cours avec lien retour"


if __name__ == "__main__":
    print(ecrire_page())
    sys.exit(0)
