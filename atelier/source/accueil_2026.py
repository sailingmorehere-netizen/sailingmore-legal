# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""L'accueil 2026 de sailingmore.fr : des cases, deux familles de chiffres, rien d'animé.

Tâche n°47 (Nicolas, 24/11/2026). Une seule source par objet :
  - le gabarit (en-tête, sélecteur de langue) reste celui du site : on le reprend de la page qu'on reçoit ;
  - tout le corps de page est écrit ici ;
  - les chiffres ne sont jamais saisis : ils sortent des fichiers de données (voir `mesures()`).

Deux usages, un seul chemin :
  python3 scripts/accueil_2026.py            réécrit projets/sailingmore/site/index.html en place
  accueil_2026.refondre(html_ancien, racine) appelé par accueil_site.py au moment d'écrire index.html

Ordre des cases de la première rangée : stages · régates · cours (JOB-LIST 2026-11-23 § 5, révisé par Nicolas).
La carte du Léman est dans la seconde rangée, jamais devant.
"""
from __future__ import annotations

import datetime
import json
import re
import sqlite3
import sys
from pathlib import Path

LANGUES = ["fr", "en", "de", "it", "es", "pt"]
MOIS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    "pt": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"],
}
# séparateur de milliers, séparateur décimal, unité du million
FORMAT = {
    "fr": (" ", ",", "M"), "en": (",", ".", "M"), "de": (".", ",", "Mio."),
    "it": (".", ",", "mln"), "es": (".", ",", "M"), "pt": (".", ",", "M"),
}


# --------------------------------------------------------------------------- mesures
def mesures(racine: Path) -> dict:
    """Tous les nombres de la page, comptés dans les fichiers. Rien n'est écrit à la main."""
    site = racine / "projets/sailingmore"
    rh = json.loads((racine / "cache/rhum/chiffres-stats.json").read_text(encoding="utf-8"))
    par = {c["cle"]: c for c in rh["chiffres"]}
    ab = rh["abonnes"]
    assert ab["total"] == ab["facebook"] + ab["instagram"] + ab["youtube"] + ab["telegram"], "abonnés : la somme ne tombe pas juste"
    assert par["abonnes"]["valeur"] == ab["total"]
    assert par["vues_mesurees"]["valeur"] == par["vues_facebook"]["valeur"] + par["vues_youtube"]["valeur"], "vues mesurées ≠ Facebook + YouTube"

    reg = json.loads((site / "regates.json").read_text(encoding="utf-8"))
    ref = reg["maj"][:10]                                   # la date des données sert de « aujourd'hui »
    avenir = [r for r in reg["regates"] if (r.get("debut") or "") >= ref and not r.get("annulee")]
    sp = json.loads((site / "site/stages-proches.json").read_text(encoding="utf-8"))
    # une offre sans date (champ vide) est permanente ; une offre datée avant le relevé n'est plus une offre
    offres = [o for o in sp["o"] if not o[7] or o[7] >= ref]
    lex = json.loads((site / "lexique.json").read_text(encoding="utf-8"))
    termes = [t for th in lex["themes"] for t in th["termes"]]
    complets = [t for t in termes if all(t["mot"].get(l) for l in lex["langues"])]
    chants = json.loads((site / "chants-de-marin.json").read_text(encoding="utf-8"))["chants"]
    bateaux = json.loads((site / "site/bateaux.json").read_text(encoding="utf-8"))["bateaux"]
    cx = sqlite3.connect(str(site / "ports.sqlite"))
    ports = cx.execute("select count(*) from ports").fetchone()[0]
    cx.close()
    return {
        "reseaux_maj": rh["maj"], "site_maj": max(ref, sp["maj"]),
        "abonnes": ab["total"], "fb": ab["facebook"], "ig": ab["instagram"], "yt": ab["youtube"], "tg": ab["telegram"],
        "vues_mesurees": par["vues_mesurees"]["valeur"], "vues_total": par["vues"]["valeur"],
        "contenus": par["contenus"]["valeur"],
        "offres": len(offres), "offres_toutes": len(sp["o"]),
        "ecoles": len({o[4] for o in offres}), "pays_offres": len({o[6] for o in offres if o[6]}),
        "regates": len(avenir), "pays_regates": len({r["pays"] for r in avenir if r.get("pays")}),
        "regates_annulees": sum(1 for r in reg["regates"] if (r.get("debut") or "") >= ref and r.get("annulee")),
        "termes": len(complets), "termes_tous": len(termes), "langues": len(lex["langues"]),
        "chants": len(chants), "chants_paroles": sum(1 for c in chants if c.get("paroles")),
        "bateaux": len(bateaux), "ports": ports,
    }


def _n(v: int, l: str) -> str:
    return f"{v:,}".replace(",", FORMAT[l][0])


def _m(v: int, l: str) -> str:
    """Millions, une décimale : 39 676 926 -> « 39,7 »."""
    s, d, _ = FORMAT[l]
    return f"{v / 1e6:.1f}".replace(".", d)


def _date(iso: str, l: str) -> str:
    a, m, j = iso[:10].split("-")
    j = int(j)
    if l == "en":
        return f"{MOIS[l][int(m) - 1]} {j}, {a}"
    if l == "de":
        return f"{j}. {MOIS[l][int(m) - 1]} {a}"
    if l in ("es", "pt"):
        return f"{j} de {MOIS[l][int(m) - 1]} de {a}"
    return f"{j}{'er' if (l == 'fr' and j == 1) else ''} {MOIS[l][int(m) - 1]} {a}"


# --------------------------------------------------------------------------- textes
def textes(x: dict) -> dict:
    """Les six langues. Un texte change dans les six le même jour."""
    T: dict = {}
    for l in LANGUES:
        n = lambda k: _n(x[k], l)
        mil = FORMAT[l][2]
        d = {}
        d["rdate"] = _date(x["reseaux_maj"], l)
        d["sdate"] = _date(x["site_maj"], l)
        d["n_abo"] = n("abonnes")
        d["n_vues"] = f"{_m(x['vues_mesurees'], l)} {mil}"
        d["n_cont"] = n("contenus")
        d["n_off"] = n("offres")
        d["n_eco"] = n("ecoles")
        d["n_reg"] = n("regates")
        d["abo_d"] = f"Facebook {n('fb')} · Instagram {n('ig')} · YouTube {n('yt')} · Telegram {n('tg')}"
        tot = f"{_m(x['vues_total'], l)} {mil}"
        T[l] = d
        T[l]["_tot"] = tot
    P = {  # texte par langue, dans l'ordre LANGUES = fr en de it es pt
        "titre": ["Stages, régates et cours de voile en Europe | Sailing More", "Sailing More — sailing courses, regattas and lessons",
                  "Sailing More — Segelkurse, Regatten und Theorie", "Sailing More — corsi di vela, regate e lezioni",
                  "Sailing More — cursos de vela, regatas y clases", "Sailing More — cursos de vela, regatas e aulas"],
        "h1": ["La plateforme de la voile.", "The sailing platform.", "Die Plattform fürs Segeln.",
               "La piattaforma della vela.", "La plataforma de la vela.", "A plataforma da vela."],
        "sous": ["Stages, régates, cours et règles, au même endroit.", "Courses, regattas, lessons and rules, in one place.",
                 "Kurse, Regatten, Theorie und Regeln an einem Ort.", "Corsi, regate, lezioni e regole, in un posto.",
                 "Cursos, regatas, clases y reglas, en un sitio.", "Cursos, regatas, aulas e regras, num só lugar."],
        # Parti V3 « par où commencer » : trois portes (public, action, fait chiffré)
        "p_titre": ["Par où commencer", "Where to start", "Wo anfangen", "Da dove iniziare", "Por dónde empezar", "Por onde começar"],
        "p1_pub": ["Je n'ai jamais navigué", "I have never sailed", "Ich bin noch nie gesegelt", "Non ho mai navigato",
                   "Nunca he navegado", "Nunca naveguei"],
        "p1_act": ["Trouver un stage près de chez moi", "Find a course near me", "Einen Kurs in meiner Nähe finden",
                   "Trovare un corso vicino a me", "Encontrar un curso cerca de mí", "Encontrar um curso perto de mim"],
        "p1_fait": ["{o} offres de stage, triées par distance puis par prix.", "{o} course offers, sorted by distance then by price.",
                    "{o} Kursangebote, nach Entfernung, dann nach Preis sortiert.", "{o} offerte di corsi, ordinate per distanza e poi per prezzo.",
                    "{o} ofertas de cursos, ordenadas por distancia y luego por precio.", "{o} ofertas de cursos, ordenadas por distância e depois por preço."],
        "p2_pub": ["Je veux un brevet", "I want a licence", "Ich will einen Schein", "Voglio una patente",
                   "Quiero un título", "Quero uma carta"],
        "p2_act": ["Réviser", "Revise", "Lernen", "Ripassare", "Repasar", "Rever a matéria"],
        "p2_fait": ["Les leçons de cours, les règles de course et {t} termes de lexique.", "Lessons, racing rules and {t} glossary terms.",
                    "Lektionen, Wettsegelregeln und {t} Glossarbegriffe.", "Lezioni, regole di regata e {t} termini di glossario.",
                    "Clases, reglas de regata y {t} términos de glosario.", "Aulas, regras de regata e {t} termos de glossário."],
        "p3_pub": ["Je régate déjà", "I already race", "Ich segle schon Regatten", "Regato già", "Ya regateo", "Já regato"],
        "p3_act": ["Le calendrier et la règle de course", "The calendar and the racing rules", "Kalender und Wettsegelregeln",
                   "Il calendario e le regole di regata", "El calendario y las reglas de regata", "O calendário e as regras de regata"],
        "p3_fait": ["{n} régates à venir, dans {p} pays.", "{n} upcoming regattas in {p} countries.", "{n} kommende Regatten in {p} Ländern.",
                    "{n} regate in programma in {p} paesi.", "{n} regatas próximas en {p} países.", "{n} regatas a seguir em {p} países."],
        "c_stages": ["Stages", "Courses", "Segelkurse", "Corsi", "Cursos", "Cursos"],
        "c_regates": ["Régates", "Regattas", "Regatten", "Regate", "Regatas", "Regatas"],
        "c_cours": ["Cours", "Lessons", "Theorie", "Lezioni", "Clases", "Aulas"],
        "l_stages": ["{o} offres de stage, dans {p} pays.", "{o} course offers in {p} countries.", "{o} Kursangebote in {p} Ländern.",
                     "{o} offerte di corsi in {p} paesi.", "{o} ofertas de cursos en {p} países.", "{o} ofertas de cursos em {p} países."],
        "l_regates": ["{n} régates à venir, dans {p} pays.", "{n} upcoming regattas in {p} countries.", "{n} kommende Regatten in {p} Ländern.",
                      "{n} regate in programma in {p} paesi.", "{n} regatas próximas en {p} países.", "{n} regatas a seguir em {p} países."],
        "l_cours": ["Les cours théoriques de voile, pour préparer la mer.", "Sailing theory lessons, to get ready for the sea.",
                    "Segeltheorie, zur Vorbereitung aufs Wasser.", "Lezioni teoriche di vela, per prepararsi al mare.",
                    "Clases teóricas de vela, para preparar la mar.", "Aulas teóricas de vela, para preparar o mar."],
        "v_stages": ["Voir les stages", "See courses", "Kurse ansehen", "Vedi i corsi", "Ver los cursos", "Ver os cursos"],
        "v_regates": ["Voir les régates", "See regattas", "Regatten ansehen", "Vedi le regate", "Ver las regatas", "Ver as regatas"],
        "v_cours": ["Voir les cours", "See lessons", "Unterricht ansehen", "Vedi le lezioni", "Ver las clases", "Ver as aulas"],
        "c_leman": ["Carte du Léman", "Lake Geneva map", "Karte des Genfersees", "Mappa del Lemano", "Mapa del Lemán", "Mapa do Lemano"],
        "l_leman": ["Préparer une sortie sur le lac.", "Plan an outing on the lake.", "Einen Ausflug auf dem See planen.",
                    "Preparare un'uscita sul lago.", "Preparar una salida en el lago.", "Preparar uma saída no lago."],
        "c_regles": ["Règles de course", "Racing rules", "Wettsegelregeln", "Regole di regata", "Reglas de regata", "Regras de regata"],
        "l_regles": ["Les règles, expliquées en clair.", "The rules, explained plainly.", "Die Regeln, klar erklärt.",
                     "Le regole, spiegate con chiarezza.", "Las reglas, explicadas con claridad.", "As regras, explicadas com clareza."],
        "c_lexique": ["Lexique", "Glossary", "Glossar", "Glossario", "Glosario", "Glossário"],
        "l_lexique": ["{t} termes en {g} langues.", "{t} terms in {g} languages.", "{t} Begriffe in {g} Sprachen.",
                      "{t} termini in {g} lingue.", "{t} términos en {g} idiomas.", "{t} termos em {g} idiomas."],
        "c_ports": ["Carte des ports", "Port map", "Hafenkarte", "Mappa dei porti", "Mapa de puertos", "Mapa de portos"],
        "l_ports": ["{n} ports et marinas.", "{n} ports and marinas.", "{n} Häfen und Marinas.",
                    "{n} porti e marine.", "{n} puertos y marinas.", "{n} portos e marinas."],
        "c_bateaux": ["Bateaux", "Boats", "Boote", "Barche", "Barcos", "Barcos"],
        "l_bateaux": ["{n} bateaux, pièce par pièce.", "{n} boats, part by part.", "{n} Boote, Teil für Teil.",
                      "{n} barche, pezzo per pezzo.", "{n} barcos, pieza a pieza.", "{n} barcos, peça a peça."],
        "c_chants": ["Chants de marins", "Sea shanties", "Seemannslieder", "Canti di marinai", "Cantos de marineros", "Cantos de marinheiros"],
        "l_chants": ["{n} chants de marins, présentés un à un.", "{n} sea shanties, presented one by one.", "{n} Seemannslieder, einzeln vorgestellt.",
                     "{n} canti di marinai, presentati uno a uno.", "{n} cantos de marineros, presentados uno a uno.", "{n} cantos de marinheiros, apresentados um a um."],
        "r_titre": ["Sailing More sur les réseaux", "Social networks", "Soziale Netzwerke", "Social", "Redes", "Redes"],
        "r_date": ["relevé le", "as of", "Stand:", "rilevato il", "datos del", "dados de"],
        "r_abo": ["abonnés", "followers", "Follower", "follower", "seguidores", "seguidores"],
        "r_vues": ["vues mesurées", "measured views", "gemessene Aufrufe", "visualizzazioni misurate", "visualizaciones medidas", "visualizações medidas"],
        "r_vues_d": ["≈ {t} au total, Instagram estimé", "≈ {t} in total, Instagram estimated", "≈ {t} insgesamt, Instagram geschätzt",
                     "≈ {t} in totale, Instagram stimato", "≈ {t} en total, Instagram estimado", "≈ {t} no total, Instagram estimado"],
        "r_cont": ["contenus publiés", "posts published", "veröffentlichte Beiträge", "contenuti pubblicati", "contenidos publicados", "conteúdos publicados"],
        "r_cont_d": ["publications Instagram et vidéos YouTube", "Instagram posts and YouTube videos", "Instagram-Beiträge und YouTube-Videos",
                     "post Instagram e video YouTube", "publicaciones de Instagram y vídeos de YouTube", "publicações do Instagram e vídeos do YouTube"],
        "s_titre": ["Ce que contient le site", "Site", "Website", "Sito", "Sitio", "Site"],
        "s_date": ["compté le", "counted on", "gezählt am", "contato il", "contado el", "contado em"],
        "s_off": ["offres de stage", "course offers", "Kursangebote", "offerte di corsi", "ofertas de cursos", "ofertas de cursos"],
        "s_eco": ["écoles, dans {p} pays", "schools, in {p} countries", "Schulen, in {p} Ländern", "scuole, in {p} paesi", "escuelas, en {p} países", "escolas, em {p} países"],
        "s_reg": ["régates à venir", "upcoming regattas", "kommende Regatten", "regate in programma", "regatas próximas", "regatas a seguir"],
        "k_jeux": ["Jeux", "Games", "Spiele", "Giochi", "Juegos", "Jogos"],
        "k_fav": ["Favoris", "Favorites", "Favoriten", "Preferiti", "Favoritos", "Favoritos"],
        "k_compte": ["Mon compte", "My account", "Mein Konto", "Il mio account", "Mi cuenta", "Minha conta"],
        "k_ann": ["Annonceurs", "Advertise", "Werben", "Pubblicità", "Anunciar", "Anunciar"],
        "cook_t": ["Aucun cookie de mesure ni de publicité.", "No analytics or advertising cookies.", "Keine Mess- oder Werbe-Cookies.",
                   "Nessun cookie di misurazione o pubblicità.", "Ninguna cookie de medición ni de publicidad.", "Nenhum cookie de medição ou de publicidade."],
        "cook_l": ["En savoir plus", "Learn more", "Mehr erfahren", "Scopri di più", "Más información", "Saiba mais"],
        "cook_b": ["J'ai compris", "Got it", "Verstanden", "Ho capito", "Entendido", "Entendi"],
    }
    for k, v in P.items():
        for i, l in enumerate(LANGUES):
            s = v[i]
            cle_n = {"l_regates": "regates", "p3_fait": "regates", "l_bateaux": "bateaux", "l_ports": "ports", "l_chants": "chants"}.get(k)
            s = (s.replace("{o}", _n(x["offres"], l))
                   .replace("{n}", _n(x[cle_n], l) if cle_n else "{n}")
                   .replace("{p}", _n(x["pays_regates"] if k in ("l_regates", "p3_fait") else x["pays_offres"], l))
                   .replace("{t}", _n(x["termes"], l) if k in ("l_lexique", "p2_fait") else T[l]["_tot"])
                   .replace("{g}", str(x["langues"])))
            T[l][k] = s
    for l in LANGUES:
        T[l].pop("_tot")
    return T


# --------------------------------------------------------------------------- pictogrammes (24 × 24, trait)
PICTO = {
    "stages": '<path d="M12 3v14M12 4c4 2 6 6 6 11h-6M12 7c-3 2-5 5-5 8h5M4 19h16l-2 2H6z"/>',
    "regates": '<path d="M6 21V4M6 4h11l-2 4 2 4H6"/>',
    "cours": '<path d="M4 5h6a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H4zM20 5h-6a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h6z"/>',
    "leman": '<path d="M12 21s-6-5.5-6-10a6 6 0 0 1 12 0c0 4.5-6 10-6 10z"/><circle cx="12" cy="11" r="2"/>',
    "regles": '<path d="M5 4h14v16H5zM9 9h6M9 13h6M9 17h3"/>',
    "lexique": '<path d="M3 19 8 5l5 14M5 14h6M16 8h5M16 12h5M16 16h5"/>',
    "ports": '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M7 11h10M5 15c0 3 3 6 7 6s7-3 7-6"/>',
    "bateaux": '<path d="M3 15h18l-3 5H6zM12 3v12M12 4l6 9h-6"/>',
    "chants": '<path d="M9 18V5l10-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
}


def _svg(nom: str) -> str:
    return ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" '
            'stroke-linecap="round" stroke-linejoin="round">' + PICTO[nom] + "</svg>")


CSS = """
.tete{max-width:62rem;margin:0 auto;padding:2.4rem 1.4rem 1.6rem;text-align:left}
.tete .marque{margin:0 0 .6rem;font-size:.78rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:#f05a5e}
.tete h1{display:block;font-size:clamp(1.7rem,5.6vw,2.9rem);line-height:1.08;letter-spacing:-.02em;text-transform:none;
  font-weight:800;max-width:40rem;text-wrap:balance}
.tete .sous{margin:.8rem 0 0;color:#9db2c6;font-size:.95rem}
.cases-2{margin-top:.9rem}
.chiffres-2026{max-width:62rem;margin:2.4rem auto 0;padding:0 1.4rem;display:grid;gap:1.4rem;grid-template-columns:3fr 2fr}
.blocn{border-top:1px solid rgba(226,58,62,.55);padding-top:.8rem;background:rgba(6,18,33,.6)}
.blocn h2{margin:0;font-size:.82rem;letter-spacing:.14em;text-transform:uppercase;color:#eef3f7}
.blocn .date{margin:.15rem 0 .9rem;font-size:.78rem;color:#9db2c6}
.nombres{display:grid;gap:1rem;grid-template-columns:repeat(3,1fr)}
.blocn-site .nombres{grid-template-columns:repeat(3,1fr)}
.nombre b{display:block;font-size:clamp(1.5rem,3.4vw,2.2rem);font-weight:300;letter-spacing:-.02em;color:#fff;line-height:1.05}
.nombre span{display:block;margin-top:.3rem;font-size:.82rem;color:#eef3f7}
.nombre small{display:block;margin-top:.2rem;font-size:.7rem;line-height:1.3;color:#9db2c6}
.liens-sobres{max-width:62rem;margin:1.8rem auto 0;padding:0 1.4rem;display:flex;flex-wrap:wrap;gap:.5rem 1.4rem;font-size:.88rem;color:#9db2c6}
.liens-sobres a{border-bottom:1px dotted rgba(159,179,200,.5)}
.liens-sobres a:hover{color:#fff}
/* Finition (tâche 51, 28/11/2026) : pas de nouvelle charte, seulement des états et des mesures.
   Échelle des écarts : .5 / 1 / 1.4 / 2.4 rem. Gris de texte unique : #9db2c6 (≥ 7:1 sur le fond nuit). */
.nombre b{font-variant-numeric:tabular-nums}
.nombre small{font-size:.74rem;line-height:1.35}
.blocn{padding-top:1rem}
.blocn .date{margin-bottom:1rem}
.liens-sobres{gap:.2rem 1.4rem}
.liens-sobres a{padding:.45rem 0;border-bottom:0;text-decoration:underline dotted rgba(159,179,200,.5);
  text-underline-offset:.3em;transition:color .18s ease,text-decoration-color .18s ease}
.liens-sobres a:hover{text-decoration-color:#e23a3e}
.liens-sobres a:focus-visible{outline:2px solid #e23a3e;outline-offset:3px;color:#fff}
@media (prefers-reduced-motion:reduce){.liens-sobres a{transition:none}}
@media (max-width:760px){
  .cases-2{margin-top:.6rem}
  .tete{padding:1.4rem 1.4rem 1rem}
  .chiffres-2026{grid-template-columns:1fr}
  .nombres{grid-template-columns:1fr 1fr 1fr;gap:.7rem}
}
@media (max-width:420px){.nombres{grid-template-columns:1fr 1fr}}
"""

import site_blocks  # noqa: E402  (le composant des carrés : une seule feuille, accueil et cours)

CSS = site_blocks.CASES_CSS + CSS



def _case(grande: bool, nom: str, href: str, plus: str = "") -> str:
    cls = "case case-grande" if grande else "case"
    v = f'<span class="v" data-t="v_{nom}"></span>' if grande else ""
    return (f'<a class="{cls}" href="{href}">{_svg(nom)}'
            f'<b data-t="c_{nom}"></b><span class="l" data-t="l_{nom}"></span>{v}</a>')


def corps(x: dict, T: dict) -> str:
    """Le HTML français ; la page se traduit ensuite par data-t à partir de T (même table, six langues)."""
    f = T["fr"]
    # on pose le texte français dans le HTML : lisible sans JavaScript, et par les moteurs de recherche
    def cas(grande, nom, href):
        h = _case(grande, nom, href)
        return re.sub(r'data-t="([^"]+)"></(b|span)>', lambda m: f'data-t="{m.group(1)}">{f[m.group(1)]}</{m.group(2)}>', h)

    grandes = "".join(cas(True, n, h) for n, h in [("stages", "stages.html"), ("regates", "regates.html"), ("cours", "cours.html")])
    petites = "".join(cas(False, n, h) for n, h in [("leman", "carte.html"), ("regles", "regles-de-course.html"), ("lexique", "lexique.html"),
                                                      ("ports", "ports.html"), ("bateaux", "bateaux.html"), ("chants", "chants-de-marin.html")])

    def nb(cle_n, cle_l, cle_d=None, exact=""):
        d = f'<small data-t="{cle_d}">{f[cle_d]}</small>' if cle_d else ""
        t = f' title="{exact}"' if exact else ""
        return f'<div class="nombre"><b data-t="{cle_n}"{t}>{f[cle_n]}</b><span data-t="{cle_l}">{f[cle_l]}</span>{d}</div>'

    fr_n = lambda v: _n(v, "fr")
    reseaux = (
        '<div class="blocn blocn-reseaux"><h2><span data-t="r_titre">%s</span></h2>'
        '<p class="date"><span data-t="r_date">%s</span> <span data-t="rdate">%s</span></p><div class="nombres">%s%s%s</div></div>'
    ) % (f["r_titre"], f["r_date"], f["rdate"],
         nb("n_abo", "r_abo", "abo_d", fr_n(x["abonnes"])),
         nb("n_vues", "r_vues", "r_vues_d", fr_n(x["vues_mesurees"])),
         nb("n_cont", "r_cont", "r_cont_d"))
    site = (
        '<div class="blocn blocn-site"><h2><span data-t="s_titre">%s</span></h2>'
        '<p class="date"><span data-t="s_date">%s</span> <span data-t="sdate">%s</span></p><div class="nombres">%s%s%s</div></div>'
    ) % (f["s_titre"], f["s_date"], f["sdate"],
         nb("n_off", "s_off"), nb("n_eco", "s_eco"), nb("n_reg", "s_reg"))
    liens = "".join(f'<a href="{h}" data-t="{k}">{f[k]}</a>' for k, h in
                    [("k_jeux", "jeux.html"), ("k_fav", "mes-favoris.html"), ("k_compte", "mon-compte.html"), ("k_ann", "annonceurs.html")])
    # les mêmes adresses de réseaux que l'ancien accueil, en liens sobres (noms propres, pas de traduction)
    reso = "".join(f'<a href="{h}" target="_blank" rel="noopener">{n}</a>' for n, h in
                   [("Facebook", "https://www.facebook.com/SailingMore"), ("Instagram", "https://www.instagram.com/sailingmorehere/"),
                    ("YouTube", "https://www.youtube.com/@SailingMore"), ("Telegram", "https://t.me/sailingmorehere"),
                    ("X", "https://x.com/SailingMore")])
    liens += reso
    # Parti V3 : trois portes, en HTML réel (lisible sans JavaScript), chiffres lus dans les données
    def porte(i, href):
        return (f'<a class="porte" href="{href}"><small data-t="p{i}_pub">{f[f"p{i}_pub"]}</small>'
                f'<b data-t="p{i}_act">{f[f"p{i}_act"]}</b><span data-t="p{i}_fait">{f[f"p{i}_fait"]}</span></a>')
    portes = (
        '<style>.portes{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:1rem;margin:1.5rem 0}'
        '.portes h2{grid-column:1/-1;margin:0;font-size:.8rem;letter-spacing:.14em;text-transform:uppercase}'
        '.porte{display:block;padding:1rem 1.1rem;border:1px solid currentColor;border-radius:2px;text-decoration:none;color:inherit;background:rgba(255,255,255,.04)}'
        '.porte small{display:block;font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;opacity:.75}'
        '.porte b{display:block;font-size:1.15rem;margin:.3rem 0}.porte span{font-size:.9rem;opacity:.85}</style>'
        f'<section class="portes" aria-label="Par où commencer"><h2 data-t="p_titre">{f["p_titre"]}</h2>'
        + porte(1, "stages.html") + porte(2, "cours.html") + porte(3, "regates.html") + '</section>')
    return f"""<!--accueil-2026-->
<style id="accueil-2026">{CSS}</style>
<section class="tete"><p class="marque">Sailing More</p><h1 data-t="h1">{f['h1']}</h1><p class="sous" data-t="sous">{f['sous']}</p></section>

{portes}
<section class="cases cases-1" aria-label="Stages, régates, cours">{grandes}</section>
<section class="cases cases-2" aria-label="Carte du Léman, règles, lexique, ports, bateaux, chants">{petites}</section>

<section class="chiffres-2026" aria-label="Chiffres">{reseaux}{site}</section>
<nav class="liens-sobres" aria-label="Jeux, favoris, compte, annonceurs">{liens}</nav>

<div class="cookies" id="cookies" hidden>
  <p><span data-t="cook_t">{f['cook_t']}</span> <a href="confidentialite.html" data-t="cook_l">{f['cook_l']}</a></p>
  <button id="cookies-ok" data-t="cook_b">{f['cook_b']}</button>
</div>

<footer>
  <a href="stages.html">Stages · Courses</a>
  <a href="regates.html">Régates · Regattas</a>
  <a href="cours.html">Cours · Lessons</a>
  <a href="regles-de-course.html">Règles · Rules</a>
  <a href="lexique.html">Lexique · Glossary</a>
  <a href="mentions-legales.html">Mentions légales · Legal notice</a>
  <a href="confidentialite.html">Confidentialité · Privacy</a>
  <a href="delete.html">Suppression de données · Data deletion</a>
  <span>© 2026 Sailing More</span>
</footer>
</div>

<script>
const T = {json.dumps(T, ensure_ascii=False, separators=(",", ":"))};
function choisir() {{
  let force = null;
  try {{ force = localStorage.getItem("sm-langue"); }} catch (e) {{}}
  if (force && force !== "auto" && T[force]) return force;
  return "fr";
}}
function appliquer(l) {{
  const d = T[l] || T.en;
  document.documentElement.lang = l;
  document.title = d.titre;
  document.querySelectorAll("[data-t]").forEach(el => {{ const v = d[el.dataset.t]; if (v !== undefined) el.textContent = v; }});
  let c = null; try {{ c = localStorage.getItem("sm-langue"); }} catch (e) {{}}
  document.querySelectorAll("#langues button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.lang === (c || "auto"))));
}}
document.querySelectorAll("#langues button").forEach(b => b.addEventListener("click", () => {{
  try {{ localStorage.setItem("sm-langue", b.dataset.lang); }} catch (e) {{}}
  appliquer(b.dataset.lang === "auto" ? choisir() : b.dataset.lang);
}}));
(function () {{
  const b = document.getElementById("cookies");
  if (!b) return;
  let vu = null; try {{ vu = localStorage.getItem("sm-cookies"); }} catch (e) {{}}
  if (!vu) b.hidden = false;
  document.getElementById("cookies-ok").addEventListener("click", () => {{
    try {{ localStorage.setItem("sm-cookies", "1"); }} catch (e) {{}}
    b.setAttribute("hidden", ""); b.style.display = "none";
  }});
}})();
appliquer(choisir());
</script>
</body>
</html>
"""


# --------------------------------------------------------------------------- assemblage
PRIORITE = ["index.html", "stages.html", "regates.html", "cours.html"]


def _ordonner_menu(mid: str) -> str:
    """Le menu suit l'ordre des priorités : accueil, stages, régates, cours, puis le reste, dans son ordre."""
    m = re.search(r'(<nav aria-label="Toutes les pages du site">)(.*?)(</nav>)', mid, re.S)
    if not m:
        return mid
    liens = re.findall(r"<a .*?</a>", m.group(2), re.S)
    cle = lambda a: re.search(r'href="([^"]+)"', a).group(1)
    tete = [a for p in PRIORITE for a in liens if cle(a) == p]
    reste = [a for a in liens if cle(a) not in PRIORITE]
    return mid[:m.start(2)] + "".join(tete + reste) + mid[m.end(2):]


def refondre(html: str, racine: Path) -> str:
    """Prend une page d'accueil (ancienne ou déjà refondue), garde son gabarit, remplace tout le corps."""
    x = mesures(racine)
    T = textes(x)
    i_body = html.index("<body>") + len("<body>")
    i_contenu = html.index('<div class="contenu">')
    i_fin = min(i for i in (html.find("<!--accueil-2026-->"), html.find('<section class="hero')) if i >= 0)
    mid = _ordonner_menu(html[i_contenu:i_fin])
    # les titres et la description du gabarit suivent la nouvelle promesse
    tete = html[:i_body]
    tete = re.sub(r"<title>.*?</title>", f"<title>{T['fr']['titre']}</title>", tete, flags=re.S)
    # Audit SEO du 24/11/2026, correction 4 : texte de l'audit, les trois nombres viennent des mesures.
    sp_ = lambda v: f"{v:,}".replace(",", " ")
    desc = (f"{sp_(x['offres'])} stages de voile à prix publiés dans {x['pays_offres']} pays, {sp_(x['regates'])} "
            "régates à venir, un cours théorique gratuit et les règles de course en clair. Le média de la voile.")
    tete = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', tete)
    tete = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{T["fr"]["titre"]}">', tete)
    tete = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', tete)
    return tete + "\n\n" + mid + corps(x, T)


def main() -> int:
    racine = Path(__file__).resolve().parents[1]
    cible = racine / "projets/sailingmore/site/index.html"
    neuf = refondre(cible.read_text(encoding="utf-8"), racine)
    cible.write_text(neuf, encoding="utf-8")
    x = mesures(racine)
    print(f"écrit {cible} · {len(neuf.encode('utf-8'))} octets")
    for k, v in x.items():
        print(f"  {k} = {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
