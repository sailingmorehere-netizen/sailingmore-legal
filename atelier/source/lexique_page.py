#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Construit la page `lexique.html` du site : le lexique de voile, avec recherche et filtres par thème.

Entrée  : `projets/sailingmore/lexique.json` — la seule source des mots (six langues par terme).
Sortie  : `projets/sailingmore/site/lexique.html`.

    python3 scripts/lexique_page.py --verifier   # contrôle le JSON (six langues, 12–25 mots) — lecture seule
    python3 scripts/lexique_page.py --site       # écrit la page dans projets/sailingmore/site
    python3 scripts/lexique_page.py --publier    # envoie la page déjà habillée de la mer, sans la réécrire

Sans drapeau, rien n'est écrit. La page est autonome : tous les termes sont embarqués dans un
`<script type="application/json">`, rien n'est chargé par `fetch`, la page s'affiche hors ligne. Une
version française est aussi écrite dans le HTML lui-même : sans JavaScript, la liste reste lisible.

Peau D5 : la page est écrite entière par `tete_page.document()` ; les passes d'habillage de l'ancienne
peau la sautent.
"""
from __future__ import annotations

import html as _html
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

ICI = Path(os.environ.get("SAILINGMORE_RACINE", "/opt/data"))
JSON = ICI / "projets/sailingmore/lexique.json"
SITE = ICI / "projets/sailingmore/site"
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_blocks import LANGUES  # noqa: E402  (une seule liste pour toutes les pages)

# Le texte de la page elle-même (titre, recherche, compteur…), dans les six langues.
UI = {
    "fr": {"titre": "Lexique de voile",
           "chapo": "Les mots de la voile, chacun expliqué en une phrase et traduit en six langues.",
           "retour": "← Sailing More", "placeholder": "Un mot, une pièce du bateau, une définition…",
           "aria": "Rechercher dans le lexique", "tous": "Tous", "theme": "Thème",
           "un": "terme", "n": "termes", "aucun": "Aucun terme ne correspond à cette recherche.",
           "desole": "Désolé pour le français : le breton de ce mot manque encore.",
           "cours": "Le cours", "stage": "Un stage à réserver", "trad": "Traduction", "mot2": "Deuxième mot", "fiche": "La fiche du bateau", "detail": "Le mot en détail"},
    "en": {"titre": "Sailing glossary",
           "chapo": "The words of sailing, each explained in one sentence and translated into six languages.",
           "retour": "← Sailing More", "placeholder": "A word, a part of the boat, a definition…",
           "aria": "Search the glossary", "tous": "All", "theme": "Theme",
           "un": "term", "n": "terms", "aucun": "No term matches this search.",
           "desole": "Sorry for the French: the Breton for this word is still missing.",
           "cours": "The lesson", "stage": "Book a course", "trad": "Translation", "mot2": "Second word", "fiche": "Boat data sheet", "detail": "The word in detail"},
    "it": {"titre": "Lessico della vela",
           "chapo": "Le parole della vela, ciascuna spiegata in una frase e tradotta in sei lingue.",
           "retour": "← Sailing More", "placeholder": "Una parola, un pezzo della barca, una definizione…",
           "aria": "Cerca nel lessico", "tous": "Tutti", "theme": "Tema",
           "un": "termine", "n": "termini", "aucun": "Nessun termine corrisponde a questa ricerca.",
           "desole": "Scusate il francese: il bretone di questa parola manca ancora.",
           "cours": "La lezione", "stage": "Prenota un corso", "trad": "Traduzione", "mot2": "Seconda parola", "fiche": "La scheda della barca", "detail": "La parola in dettaglio"},
    "es": {"titre": "Léxico de vela",
           "chapo": "Las palabras de la vela, cada una explicada en una frase y traducida a seis idiomas.",
           "retour": "← Sailing More", "placeholder": "Una palabra, una pieza del barco, una definición…",
           "aria": "Buscar en el léxico", "tous": "Todos", "theme": "Tema",
           "un": "término", "n": "términos", "aucun": "Ningún término coincide con esta búsqueda.",
           "desole": "Perdón por el francés: todavía falta el bretón de esta palabra.",
           "cours": "La lección", "stage": "Reservar un curso", "trad": "Traducción", "mot2": "Segunda palabra", "fiche": "La ficha del barco", "detail": "La palabra en detalle"},
    "pt": {"titre": "Léxico de vela",
           "chapo": "As palavras da vela, cada uma explicada numa frase e traduzida para seis línguas.",
           "retour": "← Sailing More", "placeholder": "Uma palavra, uma peça do barco, uma definição…",
           "aria": "Pesquisar no léxico", "tous": "Todos", "theme": "Tema",
           "un": "termo", "n": "termos", "aucun": "Nenhum termo corresponde a esta pesquisa.",
           "desole": "Desculpe o francês: o bretão desta palavra ainda está em falta.",
           "cours": "A lição", "stage": "Reservar um curso", "trad": "Tradução", "mot2": "Segunda palavra", "fiche": "A ficha do barco", "detail": "A palavra em detalhe"},
    "pl": {"titre": "Słownik żeglarski",
           "chapo": "Słowa żeglarstwa, każde wyjaśnione jednym zdaniem i przetłumaczone na sześć języków.",
           "retour": "← Sailing More", "placeholder": "Słowo, część łodzi, definicja…",
           "aria": "Szukaj w słowniku", "tous": "Wszystkie", "theme": "Temat",
           "un": "hasło", "n": "haseł", "aucun": "Żadne hasło nie pasuje do tego wyszukiwania.",
           "desole": "Przepraszamy za francuski: bretońskiej wersji tego słowa jeszcze brakuje.",
           "cours": "Lekcja", "stage": "Zarezerwuj kurs", "trad": "Tłumaczenie", "mot2": "Drugie słowo", "fiche": "Karta łodzi", "detail": "Słowo w szczegółach"},
    "de": {"titre": "Segel-Lexikon",
           "chapo": "Die Wörter des Segelns, jedes in einem Satz erklärt und in sechs Sprachen übersetzt.",
           "retour": "← Sailing More", "placeholder": "Ein Wort, ein Bootsteil, eine Definition…",
           "aria": "Im Lexikon suchen", "tous": "Alle", "theme": "Thema",
           "un": "Begriff", "n": "Begriffe", "aucun": "Kein Begriff passt zu dieser Suche.",
           "desole": "Entschuldigung für das Französische: Das bretonische Wort für diesen Begriff fehlt noch.",
           "cours": "Die Lektion", "stage": "Kurs buchen", "trad": "Übersetzung", "mot2": "Zweites Wort", "fiche": "Das Bootsdatenblatt", "detail": "Das Wort im Detail"},
 "el": {
  "titre": "Ιστιοπλοϊκό λεξικό",
  "chapo": "Οι λέξεις της ιστιοπλοΐας, καθεμία εξηγημένη σε μία πρόταση και μεταφρασμένη σε έξι γλώσσες.",
  "retour": "← Sailing More",
  "placeholder": "Μια λέξη, ένα μέρος του σκάφους, ένας ορισμός…",
  "aria": "Αναζήτηση στο λεξικό",
  "tous": "Όλα",
  "theme": "Θέμα",
  "un": "όρος",
  "n": "όροι",
  "aucun": "Κανένας όρος δεν ταιριάζει με αυτή την αναζήτηση.",
  "desole": "Συγγνώμη για τα γαλλικά: η βρετονική λέξη λείπει ακόμη.",
  "cours": "Το μάθημα",
  "stage": "Κλείστε ένα μάθημα",
  "trad": "Μετάφραση",
  "mot2": "Δεύτερη λέξη",
  "fiche": "Τεχνικό δελτίο σκάφους",
  "detail": "Η λέξη αναλυτικά"},
}

# Chaque mot renvoie à deux endroits (Nicolas, 25/11/2026 : « il faut que les mots des lexiques renvoient
# vers une proposition de cours lié ») : le chapitre du cours qui traite son thème, puis un stage à
# réserver. Le chapitre se choisit par thème — un mot isolé n'a pas de leçon à lui, et une table de
# 500 entrées une par une serait une devinette. `stages.html?q=<mot français>` ouvre la recherche déjà
# remplie : les stages sont écrits en français, on cherche donc toujours le mot français.
COURS_PAR_THEME = {
    "bateau": "vocabulaire", "manoeuvre": "manoeuvres", "allures": "vent", "meteo": "meteo",
    "course": "priorites", "securite": "securite", "navigation": "cap",
    "accastillage": "equiper", "types-de-bateaux": "vocabulaire", "vie-a-bord": "embarquer",
}
COURS_DEFAUT = "vocabulaire"

# Le nom de chaque langue dans sa propre langue, pour la barre de traduction en tête de page.
NOMS_LANGUES = {"fr": "français", "en": "English", "de": "Deutsch",
                "it": "italiano", "es": "español", "pt": "português"}


def numero_chapitre() -> dict[str, int]:
    """Le numéro de chaque chapitre, lu dans `cours_page.CHAPITRES` — l'ordre de ce fichier décide,
    donc un chapitre déplacé déplace les liens sans qu'on retouche cette page."""
    from cours_page import CHAPITRES
    return {c["id"]: i + 1 for i, c in enumerate(CHAPITRES)}


def ancre_cours(cle_theme: str) -> str:
    """L'ancre réelle dans `cours.html` : `#ch<N>-<langue>`, la langue étant celle de la page."""
    return COURS_PAR_THEME.get(cle_theme, COURS_DEFAUT)


def lecons(site: Path | None = None) -> dict[tuple, str]:
    """{(n, langue): page} lu dans les sommaires des cours (`cours.html`, `cours-<l>.html`) : une page par
    chapitre. Les autres glisses numérotent aussi leurs chapitres, elles ne sont pas dans ces sommaires."""
    site = site or SITE
    out = {}
    for l in LANGUES:
        f = site / ("cours.html" if l == "fr" else f"cours-{l}.html")
        if f.exists():
            for page, n in re.findall(rf'href="(cours-[a-z0-9-]+\.html)#ch(\d+)-{l}"', f.read_text(encoding="utf-8")):
                out[(int(n), l)] = page
    return out


def liens_vers(x: dict, cle_theme: str, lang: str) -> str:
    """Les deux liens d'un mot : son chapitre de cours, puis le stage à réserver."""
    from urllib.parse import quote
    e = _html.escape
    u = UI.get(lang, UI["fr"])
    n = numero_chapitre().get(ancre_cours(cle_theme), 1)
    langue = lang if lang in LANGUES else "fr"
    fiche = ""
    if x.get("fiche"):       # une classe fichée : lien vers sa fiche bateau (tâche 41)
        suffixe = "" if langue == "fr" else f"?lang={langue}"
        fiche = f'<a href="{e(x["fiche"])}{suffixe}">{e(u["fiche"])}</a>'
    return (f'<p class="vers">{fiche}<a href="lexique/{e(x["cle"])}.html">{e(u["detail"])}</a>'
            f'<a href="{lecons().get((n, langue), "cours.html")}#ch{n}-{langue}">{e(u["cours"])}</a>'
            f'<a href="stages.html?q={quote(x["mot"]["fr"])}">{e(u["stage"])}</a></p>')

# La peau (valeurs, feuille, icônes, barre, pied) vient du socle : `tete_page.peau()`. Ici seulement la mise
# en page du parti « la recherche en tête » (maquette pub/d5/lexique-V2.html), écrite avec les variables du
# socle. Commune à la page de recherche et aux fiches de mot.
CSS = """
[hidden]{display:none!important}
.enveloppe h1{margin:0 0 1.1rem}
.enveloppe a{text-underline-offset:3px}
.recherche{position:sticky;top:calc(var(--avis-top,6rem) + var(--h-avis,1.6rem));z-index:20;background:var(--blanc);
  padding:.7rem 0 .6rem;border-bottom:1.5px solid var(--filet)}
.champ{display:flex;align-items:center;gap:.6rem;border:1.5px solid var(--encre);min-height:56px;padding:.4rem .8rem}
.champ:focus-within{border-color:var(--bleu)}
.champ input{flex:1;min-width:0;border:0;outline:0;background:transparent;color:var(--encre);font:inherit;font-size:17px}
.champ svg{color:var(--etiquette)}
.filtres{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin-top:.6rem}
.etiq{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--etiquette)}
.puce,.trad button{font:inherit;font-size:13.5px;background:var(--blanc);color:var(--texte);border:1.5px solid var(--filet);
  border-radius:2px;padding:.4rem .75rem;cursor:pointer}
.puce .n{color:var(--etiquette);font-weight:400;margin-left:.35rem}
.puce:hover,.trad button:hover{border-color:var(--bleu)}
.puce[aria-pressed="true"],.trad button[aria-pressed="true"]{border-color:var(--encre);color:var(--encre);font-weight:750}
.compte{font-size:14px;color:var(--etiquette);margin:1.2rem 0 .3rem}
.compte b{font-size:30px;font-weight:800;letter-spacing:-.045em;color:var(--encre);margin-right:.2rem}
.enveloppe .chapo{margin:0 0 1rem}
.trad{display:flex;gap:.5rem;flex-wrap:wrap;align-items:center;margin:0 0 1.6rem}
.theme{margin:0 0 2.2rem;scroll-margin-top:17rem}
.theme h2{font-size:20px;border-top:3px solid var(--encre);padding-top:.9rem}
.theme h2 span{font-size:13px;font-weight:600;letter-spacing:0;color:var(--etiquette);margin-left:.5rem}
.terme{border-bottom:1px solid var(--filet);border-left:3px solid transparent;padding:.8rem 0 .8rem .7rem;scroll-margin-top:17rem}
.terme:target{border-left-color:var(--bleu);background:var(--bande)}
.terme h3{margin:0;font-size:16px;letter-spacing:-.02em}
.terme h3 a{color:var(--encre);text-decoration:none}
.terme h3 a:hover{color:var(--bleu)}
.terme .def{font-size:14.5px;margin:.2rem 0 0;max-width:68ch}
.autres{display:flex;flex-wrap:wrap;gap:.3rem;margin:.45rem 0 0;font-size:12px;color:var(--etiquette)}
.autres span{border:1px solid var(--filet);padding:0 .4rem;min-width:0;overflow-wrap:anywhere}
.autres b{color:var(--texte);font-weight:650}
.autres sup{font-size:.85em}
.vers{display:flex;flex-wrap:wrap;gap:.2rem 1.1rem;margin:.5rem 0 0;font-size:13.5px}
.vers a{padding:.25rem 0}
.terme.double{display:grid;grid-template-columns:1fr 1fr;column-gap:1.8rem}
.terme.double .autres,.terme.double .vers{grid-column:1/-1}
.vide{padding:3rem 0;color:var(--etiquette)}
#stages-proches{margin:2rem auto!important}
@media (max-width:760px){
  .filtres{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
  .filtres .etiq{display:none}
  .puce{flex:0 0 auto;min-height:44px}
  .champ{min-height:52px}
  .champ input{font-size:16px}
  .terme.double{grid-template-columns:1fr}
}
"""


def feuille() -> str:
    """Les variables tirées des valeurs du socle, puis la mise en page de la famille."""
    from peau_d5_cours import _racine_css  # noqa: PLC0415
    return _racine_css() + CSS


def barre() -> str:
    """La barre D5 du socle, le sélecteur de langue et le bandeau « site en construction » partagés."""
    import accueil_2026  # noqa: PLC0415
    import site_blocks  # noqa: PLC0415
    import tete_page  # noqa: PLC0415
    adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
    return (tete_page.peau().entete(adresses, site_blocks.selecteur_langue(LANGUES),
                                    ("stages.html", "<span>Stages de voile</span>"), actif="Lexique")
            + accueil_2026._scripts_partages())


def verification_posee(page: Path) -> str:
    """La balise Search Console déjà posée sur la page : on la garde en réécrivant."""
    ancien = page.read_text(encoding="utf-8") if page.exists() else ""
    m = re.search(r"<!--gsc-debut-->.*?<!--gsc-fin-->", ancien, re.S)
    return m.group(0) if m else ""


JS = r"""
(function(){
  var data = JSON.parse(document.getElementById('donnees-lexique').textContent);
  var UI = data.ui, LANGUES = data.langues;
  var champ = document.getElementById('champ-q');
  var liste = document.getElementById('liste-termes');
  var compte = document.getElementById('compte-termes');
  var zoneThemes = document.getElementById('themes');
  var etat = {theme:'tous', texte:''};

  // Même choix de langue que l'accueil (clé « sm-langue », « auto » = langue du navigateur) :
  // le code de l'accueil est dans un gabarit de page, on ne peut pas l'importer — voir le rapport.
  function stocke(){ try{ return localStorage.getItem('sm-langue') || 'auto'; }catch(e){ return 'auto'; } }
  /* La langue est choisie une seule fois, dans le <head> (24/11/2026). On lit le résultat. */
  function choisir(){
    var l = (typeof window.smLangue === 'function') ? window.smLangue() : 'en';
    if(l === 'bzh') l = 'fr';
    return UI[l] ? l : 'en';
  }
  var lang = choisir();
  // Le deuxième mot : la langue choisie dans la barre « Deuxième mot ». Tant qu'elle vaut null,
  // la page s'affiche normalement ; dès qu'elle diffère de `lang`, chaque terme montre les deux.
  var langB = (function(){ try{ return localStorage.getItem('sm-lexique-b') || null; }catch(e){ return null; } })();
  if (langB && langB === 'bzh') langB = null;

  function normalise(s){return (s||'').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'');}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}

  // Un thème sans terme ne s'affiche pas (ni section, ni bouton).
  var themes = data.themes.filter(function(t){ return t.termes && t.termes.length; });
  themes.forEach(function(t){
    t.termes.forEach(function(x){ x._foin = {}; LANGUES.forEach(function(l){
      x._foin[l] = normalise(x.mot[l] + ' ' + x.def[l]); }); });
  });

  function boutonsThemes(){
    var u = UI[lang];
    var h = '<span class="etiq">' + esc(u.theme) + '</span>'
      + '<button class="puce" type="button" data-theme="tous" aria-pressed="' + (etat.theme==='tous') + '">' + esc(u.tous) + '</button>';
    themes.forEach(function(t){
      h += '<button class="puce" type="button" data-theme="' + esc(t.cle) + '" aria-pressed="' + (etat.theme===t.cle) + '">' + esc(t.nom[lang]) + '<span class="n">' + t.termes.length + '</span></button>';
    });
    zoneThemes.innerHTML = h;
  }

  function carte(x, t){
    var u = UI[lang], autres = LANGUES.filter(function(l){return l!==lang && l!==langB;}).map(function(l){
      return '<span lang="' + l + '">' + l + ' <b>' + esc(x.mot[l]) + '</b></span>'; }).join('');
    // Le breton : le mot s'il est attesté, sinon le français avec le petit mot d'excuse (Nicolas,
    // 24/11/2026 : « ceux que t'as pas, tu les fais en français […] désolé pour le français »).
    if (lang !== 'bzh') {
      autres += x.mot.bzh
        ? '<span lang="br">br <b>' + esc(x.mot.bzh) + '</b></span>'
        : '<span lang="br" class="manque" title="' + esc(u.desole) + '">br <i>' + esc(x.mot.fr)
          + '</i> <sup aria-hidden="true">☺</sup></span>';
    }
    var fiche = x.fiche ? '<a href="' + esc(x.fiche) + (lang === 'fr' || lang === 'bzh' ? '' : '?lang=' + lang) + '">'
      + esc(u.fiche) + '</a>' : '';
    var n = data.cours[t.cle] || data.cours_defaut, lc = lang === 'bzh' ? 'fr' : lang;
    var lecon = (data.lecons[lc] || {})[n] || 'cours.html';
    var liens = '<p class="vers">' + fiche + '<a href="lexique/' + encodeURIComponent(x.cle) + '.html">'
      + esc(u.detail) + '</a><a href="' + lecon + '#ch' + n + '-' + lc + '">'
      + esc(u.cours) + '</a><a href="stages.html?q=' + encodeURIComponent(x.mot.fr) + '">'
      + esc(u.stage) + '</a></p>';
    if (langB && langB !== lang) {   // deux mots : le terme dans les deux langues, l'un à côté de l'autre
      return '<article class="terme double" id="' + esc(x.cle) + '">'
        + '<div class="col"><h3 lang="' + lang + '"><a href="#' + esc(x.cle) + '">'
        + esc(x.mot[lang]) + '</a></h3><p class="def" lang="' + lang + '">' + esc(x.def[lang]) + '</p></div>'
        + '<div class="col"><h3 lang="' + langB + '">' + esc(x.mot[langB]) + '</h3>'
        + '<p class="def" lang="' + langB + '">' + esc(x.def[langB]) + '</p></div>'
        + '<p class="autres">' + autres + '</p>' + liens + '</article>';
    }
    return '<article class="terme" id="' + esc(x.cle) + '">'
      + '<h3><a href="#' + esc(x.cle) + '">' + esc(x.mot[lang]) + '</a></h3>'
      + '<p class="def">' + esc(x.def[lang]) + '</p>'
      + '<p class="autres">' + autres + '</p>' + liens + '</article>';
  }

  function dessine(){
    var u = UI[lang], q = normalise(etat.texte).trim(), total = 0, h = '';
    themes.forEach(function(t){
      if(etat.theme !== 'tous' && etat.theme !== t.cle) return;
      var gardes = t.termes.filter(function(x){
        if (!q) return true;
        if (x._foin[lang].indexOf(q) !== -1) return true;
        return !!(langB && langB !== lang && x._foin[langB] && x._foin[langB].indexOf(q) !== -1);
      });
      if(!gardes.length) return;
      gardes.sort(function(a,b){ return a.mot[lang].localeCompare(b.mot[lang], lang); });
      total += gardes.length;
      h += '<section class="theme" id="theme-' + esc(t.cle) + '"><h2>' + esc(t.nom[lang]) + '<span>' + gardes.length + '</span></h2>'
        + gardes.map(function(x){ return carte(x, t); }).join('') + '</section>';
    });
    liste.innerHTML = h || '<p class="vide">' + esc(u.aucun) + '</p>';
    compte.innerHTML = '<b>' + total + '</b> ' + (total > 1 ? u.n : u.un);
  }

  function traduit(){
    var u = UI[lang];
    document.documentElement.lang = lang;
    document.title = u.titre + ' — Sailing More';
    document.querySelectorAll('[data-t]').forEach(function(el){ el.textContent = u[el.dataset.t]; });
    champ.placeholder = u.placeholder;
    champ.setAttribute('aria-label', u.aria);
    // L'état affiché suit les langues réellement en cours, pas le stockage local.
    document.querySelectorAll('#langues button').forEach(function(b){
      b.setAttribute('aria-pressed', String(b.dataset.lang === lang)); });
    document.querySelectorAll('#trad button').forEach(function(b){
      b.setAttribute('aria-pressed', String(b.dataset.lang === langB)); });
    boutonsThemes();
    dessine();
  }

  function versLAncre(){
    var id = decodeURIComponent((location.hash||'').slice(1));
    if(!id) return;
    var th = themes.filter(function(t){ return 'theme-' + t.cle === id; })[0];
    if(th){ etat = {theme:th.cle, texte:''}; champ.value = ''; boutonsThemes(); dessine(); return; }
    var el = document.getElementById(id);
    // Le terme est filtré par la recherche ou le thème : on lève les filtres pour qu'un lien direct marche.
    if(!el && (etat.texte || etat.theme !== 'tous')){
      etat = {theme:'tous', texte:''}; champ.value = ''; boutonsThemes(); dessine();
      el = document.getElementById(id);
    }
    if(el) el.scrollIntoView();
  }

  document.querySelectorAll('#langues button').forEach(function(b){
    b.addEventListener('click', function(){
      try{ localStorage.setItem('sm-langue', b.dataset.lang); }catch(e){}
      lang = UI[b.dataset.lang] ? b.dataset.lang : choisir(); traduit();
    });
  });
  // La barre de traduction commande directement la langue : passer par `choisir()` la faisait
  // dépendre du stockage local, qui lève sur certains navigateurs en aperçu local.
  document.querySelectorAll('#trad button').forEach(function(b){
    b.addEventListener('click', function(){
      // Deuxième mot : cliquer la langue déjà choisie la retire et revient à l'affichage simple.
      langB = (b.dataset.lang === langB) ? null : b.dataset.lang;
      try{ localStorage.setItem('sm-lexique-b', langB || ''); }catch(e){}
      traduit();
    });
  });
  zoneThemes.addEventListener('click', function(ev){
    var b = ev.target.closest('.puce'); if(!b) return;
    etat.theme = b.dataset.theme; boutonsThemes(); dessine();
  });
  champ.addEventListener('input', function(){ etat.texte = champ.value; dessine(); });
  window.addEventListener('hashchange', versLAncre);

  traduit();
  versLAncre();
})();
"""


def charger() -> dict:
    if not JSON.exists():
        raise SystemExit(f"{JSON} absent")
    return json.loads(JSON.read_text(encoding="utf-8"))


def sans_accent(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def themes_affichables(d: dict) -> list[dict]:
    """Un thème sans terme ne s'affiche pas."""
    return [t for t in d["themes"] if t.get("termes")]


def liste_statique(d: dict, lang: str = "fr") -> str:
    """La liste en français écrite dans le HTML : ce que voit une page sans JavaScript, ou le temps
    que le script démarre. Même balisage que `carte()` / `dessine()` dans le JS."""
    e = _html.escape
    sortie = []
    for t in themes_affichables(d):
        termes = sorted(t["termes"], key=lambda x: sans_accent(x["mot"][lang]))
        cartes = []
        for x in termes:
            autres = "".join(
                f'<span lang="{l}">{l} <b>{e(x["mot"][l])}</b></span>' for l in LANGUES if l != lang)
            if lang != "bzh":
                autres += (f'<span lang="br">br <b>{e(x["mot"]["bzh"])}</b></span>'
                           if x["mot"].get("bzh") else
                           f'<span lang="br" class="manque" title="{e(UI["fr"]["desole"])}">br '
                           f'<i>{e(x["mot"][lang])}</i> <sup aria-hidden="true">☺</sup></span>')
            cartes.append(
                f'<article class="terme" id="{e(x["cle"])}">'
                f'<h3><a href="#{e(x["cle"])}">{e(x["mot"][lang])}</a></h3>'
                f'<p class="def">{e(x["def"][lang])}</p><p class="autres">{autres}</p>'
                + liens_vers(x, t["cle"], lang) + '</article>')
        sortie.append(f'<section class="theme" id="theme-{e(t["cle"])}"><h2>{e(t["nom"][lang])}<span>{len(termes)}</span></h2>'
                      + "".join(cartes) + "</section>")
    return "".join(sortie)


def _ld_lexique(themes: list[dict]) -> str:
    """JSON-LD : fil d'Ariane + DefinedTermSet + un DefinedTerm par mot (mot et définition français, mécanique)."""
    import jsonld
    url = f"{jsonld.SITE}/lexique.html"
    ens = f"{url}#lexique"
    termes = [{"@type": "DefinedTerm", "@id": f"{url}#{x['cle']}", "name": x["mot"]["fr"],
               "description": x["def"]["fr"], "url": f"{url}#{x['cle']}", "inDefinedTermSet": {"@id": ens}}
              for t in themes for x in t["termes"]]
    jeu = {"@type": "DefinedTermSet", "@id": ens, "name": "Lexique de voile", "url": url,
           "inLanguage": "fr", "hasDefinedTerm": [{"@id": x["@id"]} for x in termes]}
    return jsonld.bloc(jsonld.fil("lexique.html", "Lexique de voile"), jeu, *termes)


def page_lexique(d: dict | None = None) -> str:
    import site_blocks  # servies() : langues ouvertes seulement
    d = d or charger()
    themes = themes_affichables(d)
    total = sum(len(t["termes"]) for t in themes)
    ui = UI["fr"]
    donnees = {"langues": LANGUES, "ui": site_blocks.servies(UI), "themes": themes,
               "cours": {c: numero_chapitre().get(a, 1) for c, a in COURS_PAR_THEME.items()},
               "cours_defaut": numero_chapitre().get(COURS_DEFAUT, 1),
               "lecons": {l: {n: p for (n, lg), p in lecons().items() if lg == l} for l in LANGUES}}
    # `</` dans un JSON embarqué fermerait le <script> : on l'échappe.
    brut = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    themes_html = (
        f'<span class="etiq">{ui["theme"]}</span>'
        '<button class="puce" type="button" data-theme="tous" aria-pressed="true">'
        f'{ui["tous"]}</button>'
        + "".join(f'<button class="puce" type="button" data-theme="{_html.escape(t["cle"])}" '
                  f'aria-pressed="false">{_html.escape(t["nom"]["fr"])}<span class="n">{len(t["termes"])}</span></button>'
                  for t in themes))
    # Audit SEO du 24/11/2026, correction 4 : textes de l'audit, le compteur vient de `total` (les termes).
    seo_titre = f"Lexique de la voile : {total} mots définis | Sailing More"
    seo_desc = (f"Bôme, choquer, lofer, empanner : {total} mots de la voile définis en une phrase, classés par "
                "thème, en six langues, chacune avec le chapitre du cours et le stage qui vont avec.")
    import stages_page  # noqa: PLC0415
    import tete_page  # noqa: PLC0415
    import trad_auto  # noqa: PLC0415
    P = tete_page.peau()
    corps = (
        barre()
        + '<main class="enveloppe">'
        '<h1 data-t="titre">' + ui["titre"] + "</h1>"
        '<div class="recherche"><div class="champ">' + P.ic("loupe") +
        f'<input id="champ-q" type="search" placeholder="{ui["placeholder"]}" '
        f'aria-label="{ui["aria"]}" autocomplete="off"></div>'
        '<div class="filtres" id="themes">' + themes_html + "</div></div>"
        f'<div class="compte" id="compte-termes" role="status" aria-live="polite">'
        f'<b>{total}</b> {ui["n"] if total > 1 else ui["un"]}</div>'
        '<p class="chapo" data-t="chapo">' + ui["chapo"] + "</p>"
        '<nav class="trad" id="trad" aria-label="' + ui["mot2"] + '">'
        '<span class="etiq" data-t="mot2">' + ui["mot2"] + "</span>"
        + "".join(f'<button type="button" data-lang="{l}">{NOMS_LANGUES[l]}</button>' for l in LANGUES)
        + "</nav>"
        '<div id="liste-termes">' + liste_statique(d) + "</div>"
        "</main>" + P.pied() +
        '<script type="application/json" id="donnees-lexique">' + brut + "</script>"
        "<script>" + JS + "</script>"
        + stages_page.BLOC_HTML + (trad_auto.BALISE % "")
    )
    return tete_page.document("lexique.html", seo_titre, seo_desc, corps, donnees=_ld_lexique(themes),
                              verification=verification_posee(SITE / "lexique.html"), css=feuille())


def verifier(d: dict) -> list[str]:
    """Contrôle en lecture seule : six langues partout, définitions de 12 à 25 mots, clés uniques."""
    problemes: list[str] = []
    if d.get("langues") != LANGUES:
        problemes.append(f"« langues » vaut {d.get('langues')}, attendu {LANGUES}")
    vues: set[str] = set()
    for t in d.get("themes", []):
        for l in LANGUES:
            if not t.get("nom", {}).get(l):
                problemes.append(f"thème {t.get('cle')} : nom {l} absent")
        for x in t.get("termes", []):
            cle = x.get("cle", "?")
            if cle in vues:
                problemes.append(f"clé en double : {cle}")
            vues.add(cle)
            for l in LANGUES:
                if not x.get("mot", {}).get(l):
                    problemes.append(f"{cle} : mot {l} absent")
                phrase = x.get("def", {}).get(l, "")
                n = len(phrase.split())
                if not 12 <= n <= 25:
                    problemes.append(f"{cle} : définition {l} de {n} mots (12 à 25 attendus)")
    return problemes


def main() -> int:
    if not any(a in sys.argv for a in ("--site", "--publier", "--verifier")):
        print("Rien à faire : --verifier (lecture seule), --site (écrit la page) ou --publier.",
              file=sys.stderr)
        return 2
    d = charger()
    problemes = verifier(d)
    n = sum(len(t["termes"]) for t in d["themes"])
    if "--verifier" in sys.argv:
        for p in problemes:
            print("ÉCHEC · " + p)
        print(("ÉCHEC" if problemes else "OK") + f" · {n} termes, {len(d['themes'])} thème(s)")
        return 1 if problemes else 0
    if problemes:
        for p in problemes:
            print("ÉCHEC · " + p)
        return 1
    if "--site" in sys.argv:
        SITE.mkdir(parents=True, exist_ok=True)
        page = page_lexique(d)
        (SITE / "lexique.html").write_text(page, encoding="utf-8")
        print(f"{SITE / 'lexique.html'} · {len(page):,} car · {n} termes".replace(",", " "))
        import lexique_mot_page  # noqa: PLC0415
        sys.modules.setdefault("lexique_page", sys.modules[__name__])
        print(lexique_mot_page.ecrire_page(SITE))
    if "--publier" in sys.argv:
        # La page est complète à la sortie du générateur (peau du socle). Cette ligne n'envoie qu'elle, en ajout au dépôt existant.
        # --publier ne réécrit pas la page.
        if not (SITE / "lexique.html").exists() or \
                'data-peau="d5"' not in (SITE / "lexique.html").read_text(encoding="utf-8"):
            print("page absente ou sans la peau D5 : lancer d'abord `accueil_site.py --site`, puis `--publier`.")
            return 1
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import accueil_site
        accueil_site.miroir_vers_sortie(["lexique.html"])
        accueil_site.publier_en_un_seul_envoi(["lexique.html"], "site : lexique de voile")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
