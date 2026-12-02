# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""L'accueil de sailingmore.fr : peau D5, parti V3 « par où commencer ».

SEUL ÉCRIVAIN de `index.html` (02/12/2026) :
  - `ecrire(dossier)` est la seule fonction qui écrit la page ; `accueil_site.py` et
    `site_story_du_jour.py` l'appellent, ils n'écrivent plus `index.html` eux-mêmes ;
  - `page(racine)` fabrique la page entière : plus rien n'est repris de l'ancien gabarit sombre ;
  - la page porte `MARQUE_D5` : les passes d'habillage de `accueil_site.py` (équilibre et ses
    webfonts, ancienne barre, mer) la sautent ;
  - les chiffres ne sont jamais saisis : ils sortent des fichiers de données (voir `mesures()`).

  python3 scripts/accueil_2026.py            réécrit projets/sailingmore/site/index.html

Charte : projets/sailingmore-designs/CHARTE-D5.md (sept valeurs, pile système, filets 1,5 px,
ni dégradé ni ombre). Barre : `peau_d5.NAV`, source unique. Maquette : pub/d5/accueil-V3.html.
"""
from __future__ import annotations

import datetime
import json
import os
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


# --------------------------------------------------------------------------- peau D5
MARQUE_D5 = '<meta name="sm-peau" content="d5">'
URL = "https://sailingmore.fr/"

# Sept valeurs de CHARTE-D5.md, pas une de plus (contrôle : scripts/verifier_accueil_d5.py).
CSS = """
*{box-sizing:border-box}
body{margin:0;background:#ffffff;color:#0b0b0c;font:400 16px/1.5 ui-sans-serif,system-ui,'Helvetica Neue',Arial,sans-serif;
  font-variant-numeric:tabular-nums}
a{color:#1c46ff}
h1,h2{margin:0;line-height:1.1;letter-spacing:-.035em;font-weight:800}
h1{font-size:clamp(30px,5.6vw,54px);max-width:22ch;text-wrap:balance}
p{margin:0 0 .8rem;color:#41454b}
svg.ic{fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto;vertical-align:-4px}
a:focus-visible,button:focus-visible,select:focus-visible{outline:2px solid #1c46ff;outline-offset:2px}
.entete{display:flex;align-items:center;gap:.7rem 1.2rem;flex-wrap:wrap;padding:.8rem 1.3rem;border-bottom:1.5px solid #e6e6e8;
  background:#ffffff;position:sticky;top:0;z-index:50}
.marque{font-weight:800;font-size:17px;letter-spacing:-.05em;text-decoration:none;color:#0b0b0c}
.marque span{color:#1c46ff}
.lg{margin-left:auto}
.lg>span{display:none}
.lg select{font:inherit;font-size:13px;color:#0b0b0c;background:#ffffff;border:1.5px solid #e6e6e8;border-radius:2px;padding:.35rem .4rem;max-width:11rem}
.nav-cta{display:inline-flex;align-items:center;gap:.38rem;background:#0b0b0c;color:#ffffff;text-decoration:none;font-size:13.5px;
  font-weight:650;padding:.5rem .9rem}
.nav{order:5;flex:0 0 100%;display:flex;flex-wrap:wrap;gap:.45rem 1.1rem;font-size:14px}
.nav a{display:inline-flex;align-items:center;gap:.38rem;color:#6b7076;text-decoration:none;white-space:nowrap}
.nav a:hover{color:#1c46ff}
.nav a.sous-page{font-size:.86em;margin-left:-.45rem;padding-left:.5rem;border-left:1.5px solid #e6e6e8}
.avis-construction{position:sticky;top:var(--avis-top,6rem);z-index:29;display:flex;align-items:center;justify-content:center;
  height:var(--h-avis,1.6rem);margin:0;padding:0 .6rem;overflow:hidden;background:#f4f5f7;color:#0b0b0c;
  border-bottom:1.5px solid #e6e6e8;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
.avis-construction span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.avis-construction span[hidden]{display:none}
.enveloppe{max-width:1100px;margin:0 auto;padding:2.2rem 1.3rem 3rem}
.chapo{font-size:17.5px;max-width:54ch;margin:1rem 0 1.8rem}
.etiquette{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#6b7076;margin:0 0 .8rem}
.portes{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:.8rem;margin:0 0 2rem}
.portes h2{grid-column:1/-1;font-size:20px}
.porte{display:block;border-top:3px solid #0b0b0c;background:#f4f5f7;padding:1.1rem 1.1rem 1.3rem;text-decoration:none;color:#0b0b0c}
.porte:hover{border-top-color:#1c46ff}
.porte .pico{display:flex;width:40px;height:40px;align-items:center;justify-content:center;border:1.5px solid #e6e6e8;background:#ffffff;margin-bottom:.7rem}
.porte small{display:block;font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#1c46ff}
.porte b{display:block;font-size:20px;letter-spacing:-.03em;line-height:1.2;margin:.4rem 0 .35rem}
.porte .f{display:block;font-size:13.5px;color:#41454b}
.cases{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:.6rem;margin:0 0 .6rem}
.case{display:grid;grid-template-columns:24px 1fr;gap:.15rem .7rem;align-content:start;border:1.5px solid #e6e6e8;border-radius:2px;
  padding:.85rem .95rem;text-decoration:none;color:#0b0b0c}
.case:hover{border-color:#1c46ff;background:#f4f5f7}
.case svg{color:#6b7076;grid-row:span 3;margin-top:.1rem}
.case b{font-size:16px;font-weight:700;letter-spacing:-.02em}
.case .l{font-size:13px;color:#6b7076}
.case .v{font-size:13px;font-weight:650;color:#0b0b0c;margin-top:.3rem}
.bloc-chiffres{border-top:3px solid #0b0b0c;padding-top:.9rem;margin-top:2.2rem}
.bloc-chiffres h2{font-size:20px}
.date{font-size:12.5px;color:#6b7076;margin:.3rem 0 .8rem}
.nombres{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem}
.nombre{border:1.5px solid #e6e6e8;padding:.9rem}
.nombre b{display:block;font-size:30px;font-weight:800;letter-spacing:-.045em;line-height:1;font-variant-numeric:tabular-nums}
.nombre span{display:block;font-size:12.5px;color:#41454b;margin-top:.35rem}
.nombre small{display:block;font-size:11.5px;color:#6b7076;margin-top:.25rem;line-height:1.35}
.liens-sobres{display:flex;flex-wrap:wrap;gap:.3rem 1.3rem;margin-top:2rem;font-size:14px}
.liens-sobres a{padding:.45rem 0}
#stages-proches{max-width:1100px!important;padding:0 1.3rem!important}
#stages-proches h2{letter-spacing:-.035em}
.cookies{position:fixed;left:1rem;right:1rem;bottom:1rem;z-index:60;max-width:62rem;margin:0 auto;display:flex;gap:1rem;
  align-items:center;justify-content:space-between;flex-wrap:wrap;background:#ffffff;border:1.5px solid #0b0b0c;padding:.8rem 1rem;font-size:13px}
.cookies p{margin:0}
.cookies button{background:#0b0b0c;color:#ffffff;border:0;padding:.55rem 1rem;font:inherit;font-weight:650;cursor:pointer}
#cookies[hidden]{display:none}
body:has(#cookies:not([hidden])) .pied{padding-bottom:7rem}
.pied{border-top:1.5px solid #e6e6e8;padding:2rem 1.3rem;font-size:13px;color:#6b7076;display:flex;flex-wrap:wrap;gap:.7rem 1.1rem}
.pied a{color:#6b7076}
.pied a:hover{color:#1c46ff}
.pied span{flex:0 0 100%}
@media (max-width:760px){
  .entete{padding:.55rem .9rem .5rem;gap:.4rem .5rem}
  .nav{flex-wrap:nowrap;overflow-x:auto;gap:.95rem;font-size:13px;padding:.2rem 0;scrollbar-width:none}
  .nav::-webkit-scrollbar{display:none}
  .nav a{flex:0 0 auto;min-height:32px}
  .lg select{max-width:5.5rem}
  .nav-cta{font-size:12px;padding:.4rem .55rem}
  .enveloppe{padding:1.4rem .9rem 2.4rem}
  h1{font-size:28px}
  .chapo{font-size:15.5px}
}
@media (max-width:520px){.nombres{grid-template-columns:1fr}}
"""


def _peau(racine: Path):
    """`work/peau_d5.py` : la barre (`NAV`) et les icônes. Une seule source, jamais recopiée."""
    dossier = str(racine / "projets/sailingmore-designs/work")
    if dossier not in sys.path:
        sys.path.insert(0, dossier)
    import peau_d5  # noqa: PLC0415
    return peau_d5


def barre(x: dict, T: dict, racine: Path) -> str:
    """La barre D5. Ordre et libellés : `peau_d5.NAV` ; adresses en ligne : `site_blocks.MENU_PAGES`
    (les maquettes de NAV pointent vers des planches). La sous-page « Les N chants » n'a pas d'adresse
    propre : elle mène à la page des chants."""
    import site_blocks  # noqa: PLC0415
    P = _peau(racine)
    adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
    retrait = ' class="sous-page"'
    liens = "".join(
        f'<a href="{adresses.get(titre, "chants-de-marin.html")}"{retrait if sous else ""}>'
        f'{P.ic(P.NAV_IC.get(titre, "fleche"), "", 13 if sous else 17)}<span>{titre}</span></a>'
        for _, titre, sous in P.NAV)
    return ('<header class="entete"><a class="marque" href="/" aria-label="Sailing More, retour à l’accueil">'
            'Sailing<span>More</span></a>'
            + site_blocks.selecteur_langue(site_blocks.LANGUES)
            + f'<a class="nav-cta" href="stages.html">{P.ic("sailboat", "", 17)}<span data-t="n_off">{T["fr"]["n_off"]}</span> <span data-t="c_stages">{T["fr"]["c_stages"]}</span></a>'
            + f'<nav class="nav" aria-label="Toutes les pages du site">{liens}</nav></header>')


def _scripts_partages() -> str:
    """Bandeau « en construction » et sélecteur de langue : ceux de `site_blocks`, sans leur feuille
    sombre (le style vit dans CSS) ; seul l'encart breton est recoloré."""
    import site_blocks  # noqa: PLC0415
    avis = site_blocks.avis_construction().replace(site_blocks._AVIS_CSS, "")
    langue = (site_blocks._LANGUE_JS.replace("#0e2338", "#f4f5f7").replace("#e8eef4", "#0b0b0c")
              .replace("rgba(255,255,255,.16)", "#e6e6e8"))
    return avis + langue


def corps(x: dict, T: dict, racine: Path) -> str:
    """Le HTML français ; la page se traduit ensuite par data-t à partir de T (même table, six langues)."""
    import stages_page  # noqa: PLC0415
    P = _peau(racine)
    f = T["fr"]

    def t(cle, balise="span", classe=""):
        c = f' class="{classe}"' if classe else ""
        return f'<{balise}{c} data-t="{cle}">{f[cle]}</{balise}>'

    def porte(i, href, icone):
        return (f'<a class="porte" href="{href}"><span class="pico">{P.ic(icone, "", 24)}</span>'
                + t(f"p{i}_pub", "small") + t(f"p{i}_act", "b") + t(f"p{i}_fait", "span", "f") + "</a>")

    def case(nom, href, icone, grande=False):
        return (f'<a class="case" href="{href}">{P.ic(icone, "", 22)}' + t(f"c_{nom}", "b") + t(f"l_{nom}", "span", "l")
                + (t(f"v_{nom}", "span", "v") if grande else "") + "</a>")

    portes = (f'<section class="portes" aria-label="Par où commencer">{t("p_titre", "h2")}'
              + porte(1, "stages.html", "bouee") + porte(2, "cours.html", "livre") + porte(3, "regates.html", "fanion")
              + "</section>")
    grandes = "".join(case(n, h, i, True) for n, h, i in
                      [("stages", "stages.html", "sailboat"), ("regates", "regates.html", "fanion"),
                       ("cours", "cours.html", "livre")])
    petites = "".join(case(n, h, i) for n, h, i in
                      [("regles", "cours-regles-de-course.html", "regle"), ("lexique", "lexique.html", "lexique"),
                       ("ports", "ports.html", "carte"), ("bateaux", "bateaux.html", "barre"),
                       ("chants", "chants-de-marin.html", "note")])

    def nb(cle_n, cle_l, cle_d=None, exact=""):
        titre = f' title="{exact}"' if exact else ""
        return (f'<div class="nombre"><b data-t="{cle_n}"{titre}>{f[cle_n]}</b>' + t(cle_l)
                + (t(cle_d, "small") if cle_d else "") + "</div>")

    def bloc(titre, date_l, date_v, nombres):
        return (f'<section class="bloc-chiffres">{t(titre, "h2")}<p class="date">{t(date_l)} {t(date_v)}</p>'
                f'<div class="nombres">{nombres}</div></section>')

    reseaux = bloc("r_titre", "r_date", "rdate",
                   nb("n_abo", "r_abo", "abo_d", _n(x["abonnes"], "fr"))
                   + nb("n_vues", "r_vues", "r_vues_d", _n(x["vues_mesurees"], "fr"))
                   + nb("n_cont", "r_cont", "r_cont_d"))
    contenu = bloc("s_titre", "s_date", "sdate", nb("n_off", "s_off") + nb("n_eco", "s_eco") + nb("n_reg", "s_reg"))
    liens = "".join(f'<a href="{h}" data-t="{k}">{f[k]}</a>' for k, h in
                    [("k_fav", "mes-favoris.html"), ("k_compte", "mon-compte.html"), ("k_ann", "annonceurs.html")])
    liens += "".join(f'<a href="{h}" target="_blank" rel="noopener">{n}</a>' for n, h in
                     [("Facebook", "https://www.facebook.com/SailingMore"), ("Instagram", "https://www.instagram.com/sailingmorehere/"),
                      ("YouTube", "https://www.youtube.com/@SailingMore"), ("Telegram", "https://t.me/sailingmorehere"),
                      ("X", "https://x.com/SailingMore")])
    return f"""<!--accueil-2026-->
{P.SPRITE}
{barre(x, T, racine)}
{_scripts_partages()}
<main class="enveloppe">
{t("h1", "h1")}
{t("sous", "p", "chapo")}
{portes}
<section class="cases" aria-label="Stages, régates, cours">{grandes}</section>
<section class="cases" aria-label="Règles, lexique, ports, bateaux, chants">{petites}</section>
{reseaux}
{contenu}
<nav class="liens-sobres" aria-label="Favoris, compte, annonceurs">{liens}</nav>
</main>

<div class="cookies" id="cookies" hidden>
  <p>{t("cook_t")} <a href="confidentialite.html" data-t="cook_l">{f['cook_l']}</a></p>
  <button id="cookies-ok" data-t="cook_b">{f['cook_b']}</button>
</div>

<footer class="pied">
  <a href="stages.html">Stages · Courses</a>
  <a href="regates.html">Régates · Regattas</a>
  <a href="cours.html">Cours · Lessons</a>
  <a href="cours-regles-de-course.html">Règles · Rules</a>
  <a href="lexique.html">Lexique · Glossary</a>
  <a href="mentions-legales.html">Mentions légales · Legal notice</a>
  <a href="confidentialite.html">Confidentialité · Privacy</a>
  <a href="delete.html">Suppression de données · Data deletion</a>
  <span>© 2026 Sailing More</span>
</footer>

<script>
const T = {json.dumps(T, ensure_ascii=False, separators=(",", ":"))};
function choisir() {{
  const l = (typeof window.smLangue === "function") ? window.smLangue() : "fr";
  return T[l] ? l : "fr";
}}
function appliquer(l) {{
  const d = T[l] || T.fr;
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
    b.setAttribute("hidden", "");
  }});
}})();
appliquer(choisir());
</script>
{stages_page.BLOC_HTML}
</body>
</html>
"""


# --------------------------------------------------------------------------- assemblage
def page(racine: Path, verification: str = "") -> str:
    """La page d'accueil entière. `verification` : le bloc Search Console déjà posé, qu'on garde."""
    import jsonld  # noqa: PLC0415
    import site_blocks  # noqa: PLC0415
    import tete_page  # noqa: PLC0415
    x = mesures(racine)
    T = textes(x)
    titre = T["fr"]["titre"]
    sp_ = lambda v: f"{v:,}".replace(",", " ")
    # Audit SEO du 24/11/2026, correction 4 : texte de l'audit, les trois nombres viennent des mesures.
    desc = (f"{sp_(x['offres'])} stages de voile à prix publiés dans {x['pays_offres']} pays, {sp_(x['regates'])} "
            "régates à venir, un cours théorique gratuit et les règles de course en clair. Le média de la voile.")
    html = f"""<!doctype html>
<!-- © 2026 Sailing More — tous droits réservés. All rights reserved. -->
<html lang="fr">
<head>{verification}<!--langue-debut-->{site_blocks.script_langue()}<!--langue-fin-->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{MARQUE_D5}
<title>{titre}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{titre}">
<meta property="og:description" content="{desc}">
{jsonld.bloc(jsonld.site_web(), jsonld.organisation())}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sailing More">
<meta property="og:image" content="{URL}og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Sailing More — la voile et la course au large, en images">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{URL}og-image.jpg">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="icon-512.png" sizes="512x512" type="image/png">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="alternate" type="application/rss+xml" title="Sailing More" href="{URL}feed.xml">
<style id="accueil-d5">{CSS}</style>
</head>
<body>
""" + corps(x, T, racine)
    return tete_page.appliquer(html, "index.html")


def ecrire(dossier: Path, racine: Path | None = None) -> Path:
    """LE seul écrivain de `index.html`."""
    racine = racine or Path(__file__).resolve().parents[1]
    cible = Path(dossier) / "index.html"
    ancien = cible.read_text(encoding="utf-8") if cible.exists() else ""
    m = re.search(r"<!--gsc-debut-->.*?<!--gsc-fin-->", ancien, re.S)
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(page(racine, m.group(0) if m else ""), encoding="utf-8")
    return cible


def main() -> int:
    racine = Path(__file__).resolve().parents[1]
    # lancé à la main dans une copie : tous les modules lisent cette copie, pas /opt/data
    os.environ.setdefault("SITE_ROOT", str(racine))
    cible = ecrire(racine / "projets/sailingmore/site", racine)
    print(f"écrit {cible} · {cible.stat().st_size} octets")
    for k, v in mesures(racine).items():
        print(f"  {k} = {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
