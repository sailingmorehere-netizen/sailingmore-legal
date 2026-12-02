#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Construit la page `library/race-situations/index.html` : « Cas de régate », la bibliothèque des situations
de course avec leurs pavillons (tâche 86, forme validée par la maquette cas-de-regate-apercu.html).

Entrée  : `cas-de-regate.json`, à côté de ce script — la seule source (six langues par cas, une référence
          vérifiée dans les RCV 2025-2028 pour chacun).
Sortie  : `projets/sailingmore/site/library/race-situations/index.html`.

    python3 scripts/cas_page.py --verifier   # contrôle le JSON — lecture seule
    python3 scripts/cas_page.py --site       # écrit la page dans projets/sailingmore/site

Ce qu'on publie : nos mots, la règle citée par son numéro, le lien vers le PDF officiel. Jamais le texte des
règles ni un cas du Case Book recopié (copyright World Sailing).

Même construction que `regles_page.py` : tous les cas sont embarqués dans un <script type="application/json">,
rien n'est chargé par `fetch`, et la liste française est aussi écrite dans le HTML (lisible sans JavaScript).
"""
from __future__ import annotations

import html as _html
import json
import os
import re
import sys
from pathlib import Path

ICI = Path(os.environ.get("SAILINGMORE_RACINE") or Path(__file__).resolve().parent.parent)
JSON = Path(__file__).resolve().parent / "cas-de-regate.json"
SITE = ICI / "projets/sailingmore/site"
SORTIE = Path("library/race-situations/index.html")
URL = "https://sailingmore.fr/library/race-situations/"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_blocks import LANGUES  # noqa: E402  (une seule liste pour toutes les pages)

MOMENTS = ["depart", "bouee", "arrivee", "annulation", "penalite", "securite"]

UI = {
    "fr": {"titre": "Cas de régate",
           "chapo": "Ce qui se passe sur l'eau, et ce que le pavillon veut dire. Une situation, un signal, une réponse — sans avoir à lire la règle entière.",
           "proc": "Procédure de départ — les cinq minutes",
           "etapes": [["5:00", "Avertissement", "pavillon de classe, 1 son — je lance le chrono"],
                      ["4:00", "Préparatoire", "P, I, Z, U ou noir, 1 son"],
                      ["1:00", "Retrait", "le préparatoire redescend, 1 son long"],
                      ["0:00", "Départ", "le pavillon de classe redescend, 1 son"]],
           "note": "On prend l'heure sur les pavillons : un son manquant ne décale rien. Chaque classe suit la précédente.",
           "prep": "Les préparatoires",
           "preps": [["P", "procédure normale"], ["I", "repasser par une extension de la ligne"],
                     ["Z", "20 % si dans le triangle, dernière minute"], ["U", "disqualifié sans audition"],
                     ["Noir", "disqualifié, et ça tient si on relance"]],
           "sit": "Situation", "rep": "Ce qu'on fait", "ref": "Référence", "regle": "Règle", "regles": "Règles",
           "defn": "Définition", "sig": "Signaux de course", "cas": "cas", "cas1": "cas",
           "pied": "Contenu vérifié sur les Règles de course à la voile 2025-2028 (corrections du 20/04/2026). Nos mots : aucun texte officiel n'est recopié.",
           "pdf": "Texte officiel (PDF)", "ariane": "Cas de régate", "moments": "Par moment de la course",
           "desc": "Cas de régate : des situations réelles de course avec leurs pavillons (départ, bouée, arrivée, annulation, pénalités, sécurité) et la réponse des règles, chacune avec sa référence."},
    "en": {"titre": "Race situations",
           "chapo": "What happens on the water, and what the flag means. One situation, one signal, one answer — without reading the whole rule.",
           "proc": "Starting procedure — the five minutes",
           "etapes": [["5:00", "Warning", "class flag, 1 sound — start your clock"],
                      ["4:00", "Preparatory", "P, I, Z, U or black, 1 sound"],
                      ["1:00", "One minute", "preparatory flag comes down, 1 long sound"],
                      ["0:00", "Start", "class flag comes down, 1 sound"]],
           "note": "Take the time from the flags: a missing sound shifts nothing. Each class follows the one before.",
           "prep": "The preparatory flags",
           "preps": [["P", "normal procedure"], ["I", "return via an extension of the line"],
                     ["Z", "20% if in the triangle, last minute"], ["U", "disqualified without a hearing"],
                     ["Black", "disqualified, and it stands if restarted"]],
           "sit": "Situation", "rep": "What to do", "ref": "Reference", "regle": "Rule", "regles": "Rules",
           "defn": "Definition", "sig": "Race Signals", "cas": "cases", "cas1": "case",
           "pied": "Checked against the Racing Rules of Sailing 2025-2028 (corrections of 20 April 2026). Our own words: no official text is copied.",
           "pdf": "Official text (PDF)", "ariane": "Race situations", "moments": "By moment of the race",
           "desc": "Race situations: real racing situations with their flags (start, mark, finish, abandonment, penalties, safety) and the answer the rules give, each with its reference."},
    "de": {"titre": "Regattafälle",
           "chapo": "Was auf dem Wasser passiert und was die Flagge bedeutet. Eine Situation, ein Signal, eine Antwort – ohne die ganze Regel zu lesen.",
           "proc": "Startprozedur — die fünf Minuten",
           "etapes": [["5:00", "Ankündigung", "Klassenflagge, 1 Ton — Uhr starten"],
                      ["4:00", "Vorbereitung", "P, I, Z, U oder Schwarz, 1 Ton"],
                      ["1:00", "Eine Minute", "Vorbereitungsflagge fällt, 1 langer Ton"],
                      ["0:00", "Start", "Klassenflagge fällt, 1 Ton"]],
           "note": "Die Zeit richtet sich nach den Flaggen: ein fehlender Ton verschiebt nichts. Jede Klasse folgt der vorherigen.",
           "prep": "Die Vorbereitungsflaggen",
           "preps": [["P", "normale Prozedur"], ["I", "über eine Verlängerung der Linie zurück"],
                     ["Z", "20 % im Dreieck, letzte Minute"], ["U", "disqualifiziert ohne Anhörung"],
                     ["Schwarz", "disqualifiziert, gilt auch bei Neustart"]],
           "sit": "Situation", "rep": "Was man tut", "ref": "Referenz", "regle": "Regel", "regles": "Regeln",
           "defn": "Definition", "sig": "Wettfahrtsignale", "cas": "Fälle", "cas1": "Fall",
           "pied": "Geprüft an den Wettfahrtregeln Segeln 2025-2028 (Korrekturen vom 20.04.2026). Unsere eigenen Worte: Kein offizieller Text wird kopiert.",
           "pdf": "Offizieller Text (PDF)", "ariane": "Regattafälle", "moments": "Nach Moment der Wettfahrt",
           "desc": "Regattafälle: echte Wettfahrtsituationen mit ihren Flaggen (Start, Marke, Ziel, Abbruch, Strafen, Sicherheit) und die Antwort der Regeln, jeweils mit Referenz."},
    "it": {"titre": "Casi di regata",
           "chapo": "Cosa succede in acqua e cosa significa la bandiera. Una situazione, un segnale, una risposta — senza leggere tutta la regola.",
           "proc": "Procedura di partenza — i cinque minuti",
           "etapes": [["5:00", "Avviso", "bandiera di classe, 1 suono — avvio il cronometro"],
                      ["4:00", "Preparatorio", "P, I, Z, U o nera, 1 suono"],
                      ["1:00", "Un minuto", "il preparatorio scende, 1 suono lungo"],
                      ["0:00", "Partenza", "la bandiera di classe scende, 1 suono"]],
           "note": "Il tempo si prende dalle bandiere: un suono mancante non sposta nulla. Ogni classe segue la precedente.",
           "prep": "I preparatori",
           "preps": [["P", "procedura normale"], ["I", "rientrare da un'estensione della linea"],
                     ["Z", "20 % se nel triangolo, ultimo minuto"], ["U", "squalificato senza udienza"],
                     ["Nera", "squalificato, vale anche se si riparte"]],
           "sit": "Situazione", "rep": "Cosa si fa", "ref": "Riferimento", "regle": "Regola", "regles": "Regole",
           "defn": "Definizione", "sig": "Segnali di regata", "cas": "casi", "cas1": "caso",
           "pied": "Verificato sulle Regole di regata della vela 2025-2028 (correzioni del 20/04/2026). Parole nostre: nessun testo ufficiale è copiato.",
           "pdf": "Testo ufficiale (PDF)", "ariane": "Casi di regata", "moments": "Per momento della regata",
           "desc": "Casi di regata: situazioni reali con le loro bandiere (partenza, boa, arrivo, annullamento, penalità, sicurezza) e la risposta delle regole, ciascuna con il suo riferimento."},
    "es": {"titre": "Casos de regata",
           "chapo": "Lo que pasa en el agua y lo que significa la bandera. Una situación, una señal, una respuesta, sin leer la regla entera.",
           "proc": "Procedimiento de salida — los cinco minutos",
           "etapes": [["5:00", "Aviso", "bandera de clase, 1 sonido — arranco el cronómetro"],
                      ["4:00", "Preparatoria", "P, I, Z, U o negra, 1 sonido"],
                      ["1:00", "Un minuto", "baja la preparatoria, 1 sonido largo"],
                      ["0:00", "Salida", "baja la bandera de clase, 1 sonido"]],
           "note": "El tiempo se toma de las banderas: un sonido que falta no desplaza nada. Cada clase sigue a la anterior.",
           "prep": "Las preparatorias",
           "preps": [["P", "procedimiento normal"], ["I", "volver por una prolongación de la línea"],
                     ["Z", "20 % si está en el triángulo, último minuto"], ["U", "descalificado sin audiencia"],
                     ["Negra", "descalificado, aunque se repita la salida"]],
           "sit": "Situación", "rep": "Qué se hace", "ref": "Referencia", "regle": "Regla", "regles": "Reglas",
           "defn": "Definición", "sig": "Señales de regata", "cas": "casos", "cas1": "caso",
           "pied": "Contrastado con el Reglamento de Regatas a Vela 2025-2028 (correcciones del 20/04/2026). Palabras nuestras: no se copia ningún texto oficial.",
           "pdf": "Texto oficial (PDF)", "ariane": "Casos de regata", "moments": "Por momento de la regata",
           "desc": "Casos de regata: situaciones reales con sus banderas (salida, baliza, llegada, anulación, penalizaciones, seguridad) y la respuesta de las reglas, cada una con su referencia."},
    "pt": {"titre": "Casos de regata",
           "chapo": "O que se passa na água e o que a bandeira significa. Uma situação, um sinal, uma resposta — sem ler a regra inteira.",
           "proc": "Procedimento de partida — os cinco minutos",
           "etapes": [["5:00", "Atenção", "bandeira de classe, 1 som — arranco o cronómetro"],
                      ["4:00", "Preparatória", "P, I, Z, U ou preta, 1 som"],
                      ["1:00", "Um minuto", "desce a preparatória, 1 som longo"],
                      ["0:00", "Partida", "desce a bandeira de classe, 1 som"]],
           "note": "O tempo toma-se pelas bandeiras: um som em falta não desloca nada. Cada classe segue a anterior.",
           "prep": "As preparatórias",
           "preps": [["P", "procedimento normal"], ["I", "regressar por um prolongamento da linha"],
                     ["Z", "20 % se no triângulo, último minuto"], ["U", "desqualificado sem audiência"],
                     ["Preta", "desqualificado, mesmo que a prova recomece"]],
           "sit": "Situação", "rep": "O que se faz", "ref": "Referência", "regle": "Regra", "regles": "Regras",
           "defn": "Definição", "sig": "Sinais de regata", "cas": "casos", "cas1": "caso",
           "pied": "Verificado nas Regras de Regata à Vela 2025-2028 (correções de 20/04/2026). Palavras nossas: nenhum texto oficial é copiado.",
           "pdf": "Texto oficial (PDF)", "ariane": "Casos de regata", "moments": "Por momento da regata",
           "desc": "Casos de regata: situações reais com as suas bandeiras (partida, bóia, chegada, anulação, penalizações, segurança) e a resposta das regras, cada uma com a sua referência."},
}

CSS = """
body{background:#0a1a2b;color:#eef3f7;font-family:system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;line-height:1.55;margin:0}
.cas-page{max-width:60rem;margin:0 auto;padding:0 1.2rem 4rem}
.cas-page .chemin{color:#6f879d;font-size:.72rem;letter-spacing:.06em;margin-top:2rem}
.cas-page .chemin a{color:inherit;text-decoration:none}
.cas-page h1{font-weight:300;font-size:clamp(1.9rem,5vw,2.7rem);margin:.7rem 0 .3rem}
.cas-page .chapo{color:#c3d2e0;max-width:38rem;margin:0 0 1rem}
.cas-page .filet{height:1px;max-width:16rem;background:linear-gradient(90deg,#e23a3e 0 34%,rgba(255,255,255,.18) 34% 100%);margin:1rem 0 2rem}
.cas-page h2{color:#9db2c6;font-weight:500;letter-spacing:.18em;font-size:.7rem;text-transform:uppercase;margin:2.6rem 0 .9rem;scroll-margin-top:6rem}
.cas-page h2 span{color:#6f879d;margin-left:.6rem;letter-spacing:.06em}
.seq{display:grid;grid-template-columns:repeat(4,1fr);gap:.6rem;margin:1rem 0 .4rem}
.etape{background:#12304d;border:1px solid rgba(255,255,255,.12);border-radius:6px;padding:.9rem .8rem}
.heure{font-size:1.5rem;font-weight:300;letter-spacing:.02em;color:#fff}
.etape b{display:block;font-size:.86rem;margin:.25rem 0 .15rem;font-weight:500}
.etape span{font-size:.78rem;color:#9db2c6}
.etape.dep{border-color:rgba(226,58,62,.55)}
.cas-page .note{font-size:.78rem;color:#8fa5b8;margin:.6rem 0 0}
.nav-moments{display:flex;flex-wrap:wrap;gap:.45rem;margin:1rem 0 0}
.nav-moments a{background:#12304d;border:1px solid rgba(255,255,255,.14);border-radius:999px;padding:.3rem .8rem;font-size:.78rem;color:#c3d2e0;text-decoration:none}
.nav-moments a:hover{border-color:#7ed6d6;color:#fff}
.cas{display:grid;gap:.9rem;margin-top:1rem}
.carte{background:#0f2740;border:1px solid rgba(255,255,255,.1);border-left:3px solid #e23a3e;border-radius:5px;padding:1rem 1.1rem}
.carte .titre{font-weight:500;font-size:1rem;margin:0 0 .55rem}
.ligne{display:grid;grid-template-columns:7.5rem 1fr;gap:.6rem;font-size:.9rem;padding:.28rem 0}
.ligne em{font-style:normal;color:#9db2c6;font-size:.74rem;letter-spacing:.1em;text-transform:uppercase;padding-top:.18rem}
.ref{font-size:.72rem;color:#7f95a8;margin-top:.6rem}
.mini{display:inline-flex;gap:.3rem;margin-left:.5rem;vertical-align:middle}
.mini b{background:#12304d;border:1px solid rgba(255,255,255,.18);border-radius:3px;padding:0 .4rem;font-size:.68rem;font-weight:600;color:#fff;letter-spacing:.04em}
.pav{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.8rem}
.pav div{background:#12304d;border:1px solid rgba(255,255,255,.14);border-radius:4px;padding:.45rem .65rem;font-size:.78rem}
.pav b{color:#fff;font-weight:600;margin-right:.35rem}
.pav i{font-style:normal;color:#9db2c6}
.pied{color:#6f879d;font-size:.75rem;margin-top:3rem;border-top:1px solid rgba(255,255,255,.1);padding-top:1rem}
.pied a{color:#9db2c6}
@media(max-width:44rem){.seq{grid-template-columns:1fr 1fr}.ligne{grid-template-columns:1fr}}
"""

JS = r"""
(function(){
  var data = JSON.parse(document.getElementById('donnees-cas').textContent);
  var UI = data.ui, MOM = data.moments, PAV = data.pavillons, CAS = data.cas, ORDRE = data.ordre;
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function choisir(){
    var l = null;
    if(typeof window.smLangue === 'function') l = window.smLangue();
    if(!l){ try{ l = localStorage.getItem('sm-langue'); }catch(e){} }
    if(!l || l === 'auto'){ l = (navigator.language || 'fr').slice(0,2).toLowerCase(); }
    if(l === 'bzh') l = 'fr';
    return UI[l] ? l : 'en';
  }
  function nomPav(p, l){ return PAV[p] ? PAV[p][l] : p; }
  function reference(c, l){
    var u = UI[l], parts = [];
    if(c.reference){ var n = c.reference.split(';').length; parts.push((n > 1 ? u.regles : u.regle) + ' ' + c.reference); }
    (c.definitions || []).forEach(function(d){ parts.push(u.defn + ' : ' + d); });
    if(c.signaux) parts.push(u.sig);
    return parts.join(' · ');
  }
  function carte(c, l){
    var u = UI[l];
    var mini = (c.pavillons || []).length ? '<span class="mini">' + c.pavillons.map(function(p){ return '<b>' + esc(nomPav(p, l)) + '</b>'; }).join('') + '</span>' : '';
    return '<div class="carte" id="' + esc(c.id) + '"><p class="titre">' + esc(c.titre[l]) + mini + '</p>'
      + '<div class="ligne"><em>' + esc(u.sit) + '</em><div>' + esc(c.situation[l]) + '</div></div>'
      + '<div class="ligne"><em>' + esc(u.rep) + '</em><div>' + esc(c.reponse[l]) + '</div></div>'
      + '<div class="ref">' + esc(u.ref) + ' — ' + esc(reference(c, l)) + '</div></div>';
  }
  function dessine(){
    var l = choisir(), u = UI[l], h = '', nav = '';
    document.documentElement.lang = l;
    document.title = u.titre + ' — Sailing More';
    document.getElementById('t-titre').textContent = u.titre;
    document.getElementById('t-chapo').textContent = u.chapo;
    document.getElementById('t-ariane').textContent = u.ariane;
    document.getElementById('t-proc').textContent = u.proc;
    document.getElementById('t-note').textContent = u.note;
    document.getElementById('t-prep').textContent = u.prep;
    document.getElementById('t-moments').textContent = u.moments;
    document.getElementById('t-pied').textContent = u.pied;
    document.getElementById('t-pdf').textContent = u.pdf;
    document.getElementById('seq').innerHTML = u.etapes.map(function(e, i){
      return '<div class="etape' + (i === 3 ? ' dep' : '') + '"><div class="heure">' + esc(e[0]) + '</div><b>' + esc(e[1]) + '</b><span>' + esc(e[2]) + '</span></div>'; }).join('');
    document.getElementById('pav').innerHTML = u.preps.map(function(p){ return '<div><b>' + esc(p[0]) + '</b><i>' + esc(p[1]) + '</i></div>'; }).join('');
    ORDRE.forEach(function(m){
      var liste = CAS.filter(function(c){ return c.moment === m; });
      if(!liste.length) return;
      nav += '<a href="#m-' + m + '">' + esc(MOM[m][l]) + '</a>';
      h += '<h2 id="m-' + m + '">' + esc(MOM[m][l]) + '<span>' + liste.length + ' ' + (liste.length > 1 ? u.cas : u.cas1) + '</span></h2><div class="cas">'
        + liste.map(function(c){ return carte(c, l); }).join('') + '</div>';
    });
    document.getElementById('nav-moments').innerHTML = nav;
    document.getElementById('liste-cas').innerHTML = h;
  }
  document.querySelectorAll('#langues button').forEach(function(b){
    b.addEventListener('click', function(){ try{ localStorage.setItem('sm-langue', b.dataset.lang); }catch(e){} dessine(); });
  });
  dessine();
})();
"""


def charger() -> dict:
    return json.loads(JSON.read_text(encoding="utf-8"))


def verifier(d: dict) -> list[str]:
    pb = []
    if d.get("langues") != LANGUES:
        pb.append(f"langues du JSON {d.get('langues')} ≠ site_blocks.LANGUES {LANGUES}")
    for l in LANGUES:
        if l not in UI:
            pb.append(f"interface absente en {l}")
    vus = set()
    for c in d["cas"]:
        if c["id"] in vus:
            pb.append(f"{c['id']} : id en double")
        vus.add(c["id"])
        if c["moment"] not in MOMENTS:
            pb.append(f"{c['id']} : moment {c['moment']}")
        for k in ("titre", "situation", "reponse"):
            for l in LANGUES:
                if not (c.get(k) or {}).get(l, "").strip():
                    pb.append(f"{c['id']} : {k} vide en {l}")
        if not (c.get("reference") or c.get("definitions") or c.get("signaux")):
            pb.append(f"{c['id']} : sans référence")
        if not c.get("source_url") or not c.get("verifie_le"):
            pb.append(f"{c['id']} : source_url ou verifie_le manquant")
    if len(d["cas"]) < 60:
        pb.append(f"{len(d['cas'])} cas : moins de 60")
    return pb


def _ref_fr(c: dict) -> str:
    u = UI["fr"]
    parts = []
    if c["reference"]:
        parts.append((u["regles"] if ";" in c["reference"] else u["regle"]) + " " + c["reference"])
    parts += [f"{u['defn']} : {x}" for x in c.get("definitions", [])]
    if c.get("signaux"):
        parts.append(u["sig"])
    return " · ".join(parts)


def carte_fr(d: dict, c: dict) -> str:
    e = _html.escape
    u = UI["fr"]
    mini = ""
    if c["pavillons"]:
        mini = '<span class="mini">' + "".join(
            f"<b>{e(d['pavillons'].get(p, {}).get('fr', p))}</b>" for p in c["pavillons"]) + "</span>"
    return (f'<div class="carte" id="{e(c["id"])}"><p class="titre">{e(c["titre"]["fr"])}{mini}</p>'
            f'<div class="ligne"><em>{e(u["sit"])}</em><div>{e(c["situation"]["fr"])}</div></div>'
            f'<div class="ligne"><em>{e(u["rep"])}</em><div>{e(c["reponse"]["fr"])}</div></div>'
            f'<div class="ref">{e(u["ref"])} — {e(_ref_fr(c))}</div></div>')


def page(d: dict) -> str:
    import jsonld
    import site_blocks
    e = _html.escape
    u = UI["fr"]
    donnees = {"ui": UI, "moments": d["moments"], "pavillons": d["pavillons"], "cas": d["cas"], "ordre": MOMENTS}
    brut = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    # La barre vient de site_blocks ; la page vit dans un sous-dossier : ses liens relatifs deviennent absolus.
    barre = re.sub(r'href="(?![/#]|https?:|mailto:)([^"]+)"', r'href="/\1"',
                   site_blocks.entete_site(str(SORTIE), LANGUES))
    h2 = ""
    nav = ""
    for m in MOMENTS:
        liste = [c for c in d["cas"] if c["moment"] == m]
        if not liste:
            continue
        nom = d["moments"][m]["fr"]
        nav += f'<a href="#m-{m}">{e(nom)}</a>'
        h2 += (f'<h2 id="m-{m}">{e(nom)}<span>{len(liste)} {u["cas"] if len(liste) > 1 else u["cas1"]}</span></h2>'
               '<div class="cas">' + "".join(carte_fr(d, c) for c in liste) + "</div>")
    etapes = "".join(f'<div class="etape{" dep" if i == 3 else ""}"><div class="heure">{e(a)}</div><b>{e(b)}</b>'
                     f'<span>{e(c)}</span></div>' for i, (a, b, c) in enumerate(u["etapes"]))
    preps = "".join(f"<div><b>{e(a)}</b><i>{e(b)}</i></div>" for a, b in u["preps"])
    titre_seo = f"{u['titre']} — pavillons et règles de course | Sailing More"
    article = {"@type": "Article", "headline": u["titre"], "inLanguage": "fr", "description": u["desc"],
               "mainEntityOfPage": URL, "url": URL, "author": {"@id": jsonld.ORG_ID}, "publisher": {"@id": jsonld.ORG_ID}}
    fil = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": f"{jsonld.SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "library", "item": f"{jsonld.SITE}/library/"},
        {"@type": "ListItem", "position": 3, "name": u["titre"], "item": URL}]}
    return (
        '<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{e(titre_seo)}</title>"
        f'<link rel="canonical" href="{URL}">'
        f'<meta name="description" content="{e(u["desc"], quote=True)}">'
        + jsonld.bloc(fil, article, jsonld.organisation())
        + jsonld.social(f"{SORTIE.parent.as_posix()}/", titre_seo, u["desc"])
        + "<style>" + site_blocks.ENTETE_CSS + CSS + "</style></head><body>"
        + barre +
        '<main class="cas-page">'
        '<div class="chemin"><a href="/">sailingmore.fr</a> / <a href="/library/race-situations/">library</a> / race-situations</div>'
        f'<h1 id="t-titre">{e(u["titre"])}</h1><p class="chapo" id="t-chapo">{e(u["chapo"])}</p>'
        '<div class="filet"></div>'
        f'<span id="t-ariane" hidden>{e(u["ariane"])}</span>'
        f'<h2 id="t-proc">{e(u["proc"])}</h2><div class="seq" id="seq">{etapes}</div>'
        f'<p class="note" id="t-note">{e(u["note"])}</p>'
        f'<h2 id="t-moments">{e(u["moments"])}</h2><nav class="nav-moments" id="nav-moments">{nav}</nav>'
        f'<div id="liste-cas">{h2}</div>'
        f'<h2 id="t-prep">{e(u["prep"])}</h2><div class="pav" id="pav">{preps}</div>'
        f'<p class="pied"><span id="t-pied">{e(u["pied"])}</span> '
        f'<a id="t-pdf" href="{e(d["edition"]["pdf"])}" rel="noopener">{e(u["pdf"])}</a></p>'
        "</main>"
        '<script type="application/json" id="donnees-cas">' + brut + "</script>"
        "<script>" + JS + "</script></body></html>\n"
    )


def ecrire_page(dossier: Path) -> int:
    """Appelée par `accueil_site.py` : écrit la page et rend le nombre de cas, ou 0 sans rien écrire si le JSON est refusé."""
    try:
        d = charger()
    except (ValueError, OSError) as ex:
        print(f"cas de régate non écrits : cas-de-regate.json illisible ({ex})", file=sys.stderr)
        return 0
    pb = verifier(d)
    if pb:
        print(f"cas de régate non écrits : {len(pb)} point(s) (python3 scripts/cas_page.py --verifier)", file=sys.stderr)
        return 0
    cible = dossier / SORTIE
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(page(d), encoding="utf-8")
    return len(d["cas"])


def main() -> int:
    if not any(a in sys.argv for a in ("--site", "--verifier")):
        print("Rien à faire : --verifier (lecture seule) ou --site (écrit la page).", file=sys.stderr)
        return 2
    d = charger()
    pb = verifier(d)
    for p in pb:
        print("ÉCHEC · " + p)
    if "--verifier" in sys.argv:
        print(("OK" if not pb else "ÉCHEC") + f" · {len(d['cas'])} cas")
        return 1 if pb else 0
    if pb:
        return 1
    n = ecrire_page(SITE)
    print(f"{SITE / SORTIE} · {n} cas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
