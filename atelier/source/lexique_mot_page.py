#!/usr/bin/env python3
"""Une page par mot du lexique : `site/lexique/<cle>.html`.

Entrée  : `projets/sailingmore/lexique.json` (les mots) + `site/cours.html` (les phrases du cours).
Sortie  : `projets/sailingmore/site/lexique/<cle>.html`, une page par mot.

La page dit, en six langues : le mot, sa définition, la phrase du cours qui le traite, deux questions
pour s'entraîner et le stage à réserver. Le contenu n'est **pas** écrit à la main : il est tiré des deux
sources ci-dessus à chaque construction. Un mot qui entre dans le cours reçoit sa question tout seul,
c'est le « mode auto » voulu par Nicolas le 25/11/2026 (« Oui en mode auto ensuite compris ? »).

Appelé par `lexique_page.py --site`, qui est le seul chemin de construction du lexique.
"""
from __future__ import annotations

import hashlib
import html as _html
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import quote

import jsonld
import tete_page

LGS = ["fr", "en", "de", "it", "es", "pt"]
NOMS_LANGUES = {"fr": "français", "en": "English", "de": "Deutsch",
                "it": "italiano", "es": "español", "pt": "português"}

# Le texte de la page elle-même, dans les six langues.
UI = {
    "fr": {"ou": "Où l'apprendre", "questions": "Deux questions pour l'apprendre",
           "stage": "Réserver un stage", "voisins": "Les mots de la même famille",
           "prec": "Mot précédent", "suiv": "Mot suivant", "cours": "Le cours",
           "traductions": "Le mot dans six langues", "juste": "Bonne réponse.",
           "faux": "Non — la bonne réponse était :", "lexique": "Lexique",
           "retour": "← Sailing More", "detail": "Le mot en détail"},
    "en": {"ou": "Where to learn it", "questions": "Two questions to learn it",
           "stage": "Book a course", "voisins": "Words of the same family",
           "prec": "Previous word", "suiv": "Next word", "cours": "The lesson",
           "traductions": "The word in six languages", "juste": "Correct.",
           "faux": "No — the right answer was:", "lexique": "Glossary",
           "retour": "← Sailing More", "detail": "The word in detail"},
    "de": {"ou": "Wo man es lernt", "questions": "Zwei Fragen zum Lernen",
           "stage": "Kurs buchen", "voisins": "Wörter derselben Familie",
           "prec": "Voriges Wort", "suiv": "Nächstes Wort", "cours": "Die Lektion",
           "traductions": "Das Wort in sechs Sprachen", "juste": "Richtig.",
           "faux": "Nein — richtig war:", "lexique": "Lexikon",
           "retour": "← Sailing More", "detail": "Das Wort im Detail"},
    "it": {"ou": "Dove impararlo", "questions": "Due domande per impararlo",
           "stage": "Prenota un corso", "voisins": "Le parole della stessa famiglia",
           "prec": "Parola precedente", "suiv": "Parola successiva", "cours": "La lezione",
           "traductions": "La parola in sei lingue", "juste": "Risposta giusta.",
           "faux": "No — la risposta giusta era:", "lexique": "Lessico",
           "retour": "← Sailing More", "detail": "La parola in dettaglio"},
    "es": {"ou": "Dónde aprenderlo", "questions": "Dos preguntas para aprenderlo",
           "stage": "Reservar un curso", "voisins": "Las palabras de la misma familia",
           "prec": "Palabra anterior", "suiv": "Palabra siguiente", "cours": "La lección",
           "traductions": "La palabra en seis idiomas", "juste": "Respuesta correcta.",
           "faux": "No — la respuesta correcta era:", "lexique": "Léxico",
           "retour": "← Sailing More", "detail": "La palabra en detalle"},
    "pt": {"ou": "Onde o aprender", "questions": "Duas perguntas para o aprender",
           "stage": "Reservar um curso", "voisins": "As palavras da mesma família",
           "prec": "Palavra anterior", "suiv": "Palavra seguinte", "cours": "A lição",
           "traductions": "A palavra em seis línguas", "juste": "Resposta certa.",
           "faux": "Não — a resposta certa era:", "lexique": "Léxico",
           "retour": "← Sailing More", "detail": "A palavra em detalhe"},
}

# La deuxième question : « comment dit-on … ? », vers le français, ou vers l'anglais pour un lecteur
# francophone. Elle marche pour les 505 mots, même ceux que le cours ne traite pas encore.
Q_TRAD = {
    "fr": [("en", "Comment dit-on « {m} » en anglais ?"),
           ("de", "Et en allemand ?")],
    "en": [("fr", "How do you say « {m} » in French?"),
           ("de", "And in German?")],
    "de": [("fr", "Wie sagt man « {m} » auf Französisch?"),
           ("en", "Und auf Englisch?")],
    "it": [("fr", "Come si dice « {m} » in francese?"),
           ("en", "E in inglese?")],
    "es": [("fr", "¿Cómo se dice « {m} » en francés?"),
           ("en", "¿Y en inglés?")],
    "pt": [("fr", "Como se diz « {m} » em francês?"),
           ("en", "E em inglês?")],
}

# L'entrée de la première question, dans la langue du lecteur.
Q_TROU = {"fr": "Quel mot manque ?", "en": "Which word is missing?", "de": "Welches Wort fehlt?",
          "it": "Quale parola manca?", "es": "¿Qué palabra falta?", "pt": "Que palavra falta?"}

# Parti « la fiche ». Les valeurs et la feuille de base viennent du socle (voir `lexique_page.feuille`).
CSS_PLUS = """
.enveloppe{max-width:820px}
.fil{display:flex;flex-wrap:wrap;gap:.2rem .9rem;font-size:13.5px;margin:0 0 1.4rem}
.enveloppe .def-mot{font-size:19px;color:var(--encre);max-width:54ch;margin:0 0 1.8rem}
.bloc{border-top:3px solid var(--encre);padding-top:.9rem;margin:0 0 2rem}
.bloc h2{font-size:20px;margin:0 0 .8rem}
.citation{margin:0 0 .8rem;padding:.7rem .9rem;background:var(--bande);font-size:15px}
table.langues-mot{width:100%;border-collapse:collapse;font-size:14.5px}
.langues-mot th,.langues-mot td{text-align:left;padding:.45rem 0;border-bottom:1px solid var(--filet)}
.langues-mot th{width:9rem;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette)}
.q{margin:0 0 1.2rem}
.q p{margin:0 0 .5rem}
.q .choix{display:flex;gap:.5rem;flex-wrap:wrap}
.q button{font:inherit;font-size:14px;background:var(--blanc);color:var(--texte);border:1.5px solid var(--filet);
  border-radius:2px;padding:.45rem .8rem;cursor:pointer}
.q button:hover{border-color:var(--bleu)}
.q button.juste{background:var(--encre);border-color:var(--encre);color:var(--blanc)}
.q button.juste::before{content:"\\2713\\00a0"}
.q button.faux{border-style:dashed;text-decoration:line-through;color:var(--etiquette)}
.q .dit{font-size:13px;color:var(--etiquette);margin-top:.4rem;min-height:1em}
.stage-lien{display:inline-block;background:var(--encre);color:var(--blanc);text-decoration:none;font-size:13.5px;
  font-weight:650;padding:.55rem 1rem}
.voisins .terme{padding-left:0;border-left:0}
.pas{display:flex;justify-content:space-between;gap:1rem;border-top:1px solid var(--filet);padding-top:1rem;font-size:14px}
.fiches-bateaux{border:1.5px solid var(--filet);padding:.8rem 1rem;margin:1.6rem 0 0;font-size:14px}
"""

JS = r"""
(function(){
  var D = null;
  try{ D = JSON.parse(document.getElementById('mot-donnees').textContent); }catch(e){ return; }
  function choisir(){ return (typeof window.smLangue === 'function') ? window.smLangue() : 'fr'; }
  var L = choisir();
  if(D.langues.indexOf(L) < 0) L = 'fr';
  var u = D.ui[L] || D.ui.fr;
  function txt(id, v){ var e = document.getElementById(id); if(e && v != null) e.textContent = v; }
  function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }

  function questions(){
    var z = document.getElementById('zone-q'); if(!z) return;
    var qs = D.questions[L] || [], out = '';
    qs.forEach(function(q, i){
      out += '<div class="q" data-i="' + i + '"><p>' + esc(q.q) + '</p><div class="choix">';
      q.a.forEach(function(c, j){ out += '<button type="button" data-bon="' + (j === q.bon ? 1 : 0) + '">' + esc(c) + '</button>'; });
      out += '</div><div class="dit"></div></div>';
    });
    z.innerHTML = out;
  }

  function cours(){
    var z = document.getElementById('zone-cours'); if(!z) return;
    var c = D.cours[L] || D.cours.fr;
    var lg = D.cours[L] ? L : 'fr';
    if(!c){ z.innerHTML = ''; return; }
    z.innerHTML = (c.phrase ? '<p class="citation">« ' + esc(c.phrase) + ' »</p>' : '')
      + '<a class="chap-lien"></a>';
    var a = z.querySelector('.chap-lien');
    if(a){ a.textContent = c.titre; a.href = '../' + c.page + '#ch' + c.n + '-' + lg; }
  }

  function apply(){
    txt('titre', D.mot[L]); txt('def', D.def[L]);
    txt('t-ou', u.ou); txt('t-questions', u.questions); txt('t-stage', u.stage);
    txt('t-voisins', u.voisins); txt('t-trad', u.traductions);
    txt('l-lexique', u.lexique); txt('l-retour', u.retour);
    var stage = document.getElementById('lien-stage'); if(stage) stage.textContent = u.stage;
    var th = document.getElementById('lien-theme'); if(th) th.textContent = D.theme.nom[L];
    questions(); cours();
    document.querySelectorAll('.voisins .terme').forEach(function(el, i){
      var v = D.voisins[i]; if(!v) return;
      el.querySelector('a').textContent = v.mot[L]; el.querySelector('.def').textContent = v.def[L];
    });
    document.querySelectorAll('[data-mot]').forEach(function(a){
      var m = JSON.parse(a.dataset.mot); a.textContent = a.dataset.sens === 'prec' ? '← ' + m[L] : m[L] + ' →';
    });
    var origine = document.getElementById('origine'); if(origine) origine.hidden = (L !== 'fr');
    document.querySelectorAll('td[data-lg]').forEach(function(c){ c.textContent = D.mot[c.dataset.lg]; });
  }

  document.addEventListener('click', function(ev){
    var b = ev.target.closest ? ev.target.closest('.q button') : null;
    if(!b) return;
    var box = b.closest('.q'), dit = box.querySelector('.dit');
    box.querySelectorAll('button').forEach(function(x){ x.classList.remove('juste','faux'); });
    var bon = b.dataset.bon === '1';
    b.classList.add(bon ? 'juste' : 'faux');
    var i = +box.dataset.i, q = (D.questions[L] || [])[i];
    if(bon){ dit.textContent = u.juste; }
    else{
      box.querySelectorAll('button').forEach(function(x){ if(x.dataset.bon === '1') x.classList.add('juste'); });
      dit.textContent = u.faux + ' ' + (q ? q.a[q.bon] : '');
    }
  });

  document.querySelectorAll('#langues button').forEach(function(b){
    b.addEventListener('click', function(){
      var v = b.dataset.lang;
      try{ localStorage.setItem('sm-langue', v); }catch(e){}
      L = v === 'auto' ? choisir() : v;
      if(D.langues.indexOf(L) < 0) L = 'fr';
      u = D.ui[L] || D.ui.fr;
      document.documentElement.lang = L;
      apply();
    });
  });

  apply();
})();
"""


# ── les sources ────────────────────────────────────────────────────────────────────────────────
def _plat(t: str) -> str:
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = _html.unescape(t)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s+([,.;:!?»’])", r"\1", t)   # pas d'espace avant la ponctuation
    t = re.sub(r"([«‘])\s+", r"\1", t)
    t = re.sub(r"([’'])\s+", r"\1", t)         # l' étrave -> l'étrave
    return t.strip()


def _nu(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[\u0300-\u036f]", "", s)


def _a_trou(texte: str, mot: str) -> str:
    """Remplace le mot par « … » dans un texte, accents compris, en gardant le reste intact."""
    if len(mot) < 3:
        return texte
    nfd = unicodedata.normalize("NFD", texte)
    base = "".join(c for c in unicodedata.normalize("NFD", mot)
                   if not unicodedata.combining(c)).lower()
    frag = "".join(r"\s+" if c.isspace() else re.escape(c) + "[\u0300-\u036f]*" for c in base)
    remplace, n = re.subn(r"\b" + frag + r"\b", "…", nfd, count=1, flags=re.I)
    return unicodedata.normalize("NFC", remplace) if n else texte


def sections(site: Path) -> dict[tuple, dict]:
    """Les chapitres du cours publié (une page par chapitre et par langue) : {(n, langue): {titre, texte, page}}."""
    from lexique_page import lecons  # noqa: PLC0415 (import circulaire)
    out = {}
    for nom in sorted(set(lecons(site).values())):
        f = site / nom
        if not f.exists():
            continue
        h = f.read_text(encoding="utf-8")
        for m in re.finditer(r'<section[^>]*id="ch(\d+)-([a-z]{2})"[^>]*>(.*?)</section>', h, flags=re.S):
            n, lg, corps = int(m.group(1)), m.group(2), m.group(3)
            t = re.search(r"<h([12])[^>]*>(.*?)</h\1>", corps, flags=re.S)
            titre = _plat(re.sub(r'<span class="no">.*?</span>', "", t.group(2))) if t else ""
            titre = re.sub(r"^\d+\s*", "", titre)
            texte = re.sub(r"<(svg|figure|h[1-6])\b[^>]*>.*?</\1>", ". ", corps, flags=re.S)
            texte = re.sub(r"(?<!\.)([.!?])\.(?!\.)", r"\1", _plat(texte))     # le point ajouté en trop
            out[(n, lg)] = {"titre": titre, "texte": texte, "page": f.name}
    return out


def _phrase(texte: str, motif: str) -> str:
    for p in re.split(r"(?<=[.!?])\s+", texte):
        if re.search(motif, _nu(p)):
            p = p.strip()
            if 12 <= len(p.split()) <= 40:
                return p
    return ""


def ou_est(mot: dict, secs: dict, prefere: int | None = None) -> dict:
    """Pour chaque langue : le chapitre du cours qui parle le plus du mot, et la phrase qui le porte."""
    res = {}
    for lg in LGS:
        res[lg] = None
        m = _nu(mot.get(lg, "")).strip()
        p = secs.get((prefere, lg)) if prefere else None
        if p:       # la leçon du thème, même quand le mot n'y est pas cité
            res[lg] = {"n": prefere, "titre": p["titre"], "page": p["page"], "phrase": ""}
        if len(m) < 3:
            continue
        motif = r"\b" + re.escape(m) + r"\b"
        best = None
        for (n, l), s in secs.items():
            if l != lg:
                continue
            c = len(re.findall(motif, _nu(s["texte"])))
            if not c:
                continue
            if best is None or c > best[0] or (c == best[0] and n < best[1]):
                best = (c, n, s)
        # Le chapitre du thème d'abord : c'est celui que le lexique annonce déjà au lecteur.
        if p and re.search(motif, _nu(p["texte"])):
            best = (1, prefere, p)
        if best:
            res[lg] = {"n": best[1], "titre": best[2]["titre"], "page": best[2]["page"],
                       "phrase": _phrase(best[2]["texte"], motif)}
    return res


def _melange(cle: str, items: list) -> list:
    """Ordre stable (même page à chaque construction) mais pas alphabétique."""
    return sorted(items, key=lambda s: hashlib.sha256((cle + "·" + s).encode()).hexdigest())


def questions(cle: str, mot: dict, defs: dict, cours: dict, voisins: list) -> dict:
    """Deux questions par langue, tirées des sources : la phrase du cours à trous, la définition à trous.

    Rien n'est écrit à la main : les questions suivent le cours et le lexique quand ils changent. Les
    deux mauvaises réponses sont deux mots de la même famille, donc plausibles.
    """
    res = {}
    for lg in LGS:
        m = mot.get(lg, "")
        if len(m) < 3:
            continue
        dispo = [v["mot"][lg] for v in voisins if v["mot"].get(lg) and v["mot"][lg].lower() != m.lower()]
        autres = _melange(cle + lg, dispo)[:2]
        if len(autres) < 2:
            continue
        qs = []
        c = cours.get(lg)
        if c and c.get("phrase"):
            trou = _a_trou(c["phrase"], m)
            if "…" in trou:
                choix = _melange(cle + lg + "c", [m] + autres)
                qs.append({"q": Q_TROU[lg] + " « " + trou + " »",
                           "a": choix, "bon": choix.index(m)})
        # 2 et 3. les traductions : le mot dans une autre langue, deux mots voisins pour brouiller.
        for k, (cible, gabarit) in enumerate(Q_TRAD[lg]):
            bon_mot = mot.get(cible, "")
            faux = [v["mot"][cible] for v in voisins
                    if v["mot"].get(cible) and v["mot"][cible] != bon_mot]
            faux = _melange(cle + lg + "t" + str(k), faux)[:2]
            if len(bon_mot) >= 2 and len(faux) == 2:
                choix = _melange(cle + lg + "td" + str(k), [bon_mot] + faux)
                qs.append({"q": gabarit.format(m=m), "a": choix, "bon": choix.index(bon_mot)})
        if qs:
            res[lg] = qs[:2]      # le titre en annonce deux
    return res


def origines() -> dict:
    """Les formes anciennes relevées au CNRTL (`lexique_origine.py`). On ne garde qu'une glose marine."""
    from lexique_page import ICI  # noqa: PLC0415 (import circulaire)
    f = ICI / "projets/sailingmore/9-cours/socle/recherche-langues/origines-fr.json"
    if not f.exists():
        return {}
    marin = re.compile(r"\b(navires?|nefs?|vaisseaux?|bateaux?|m[aâ]ts?|mer|marine?)\b", re.I)
    return {k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if marin.search(v.get("glose", ""))}


# ── la page ───────────────────────────────────────────────────────────────────────────────────
def page_mot(entree: dict, voisins: list, prec: dict | None, suiv: dict | None,
             ou: dict, url_theme: str, origine: dict | None = None, verification: str = "",
             retour_fiches: str = "") -> str:
    from lexique_page import barre, feuille  # noqa: PLC0415 (import circulaire)
    import trad_auto  # noqa: PLC0415
    P = tete_page.peau()
    e = _html.escape
    x, theme = entree["x"], entree["theme"]
    cle = x["cle"]
    fr = "fr"
    qs = questions(cle, x["mot"], x["def"], ou, voisins)
    vi = [{"cle": v["cle"], "mot": v["mot"], "def": v["def"]} for v in voisins]
    donnees = {"langues": LGS, "cle": cle, "ui": UI,
               "theme": {"cle": theme["cle"], "nom": theme["nom"]},
               "mot": {lg: x["mot"][lg] for lg in LGS},
               "def": {lg: x["def"][lg] for lg in LGS},
               "cours": ou, "questions": qs, "voisins": vi}
    brut = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    # Le chapitre français, écrit en dur pour les moteurs de recherche.
    c = ou.get(fr)
    bloc_cours = (f'<p class="citation">« {e(c["phrase"])} »</p>' if c and c["phrase"] else "") + (
        f'<a class="chap-lien" href="../{c["page"]}#ch{c["n"]}-fr">{e(c["titre"])}</a>' if c else "")

    # Les questions françaises, écrites en dur (le script les reconstruit pour les autres langues).
    qhtml = []
    for i, q in enumerate(qs.get(fr, [])):
        boutons = "".join(f'<button type="button" data-bon="{1 if j == q["bon"] else 0}">{e(a)}</button>'
                          for j, a in enumerate(q["a"]))
        qhtml.append(f'<div class="q" data-i="{i}"><p>{e(q["q"])}</p>'
                     f'<div class="choix">{boutons}</div><div class="dit"></div></div>')

    voisins_html = "".join(
        f'<div class="terme"><h3><a href="{e(v["cle"])}.html">{e(v["mot"][fr])}</a></h3>'
        f'<p class="def">{e(v["def"][fr])}</p></div>' for v in voisins)

    def pas(v, sens):
        if not v:
            return "<span></span>"
        mots = e(json.dumps({lg: v["mot"][lg] for lg in LGS}, ensure_ascii=False))
        texte = f'← {e(v["mot"][fr])}' if sens == "prec" else f'{e(v["mot"][fr])} →'
        return f'<a href="{e(v["cle"])}.html" data-sens="{sens}" data-mot="{mots}">{texte}</a>'

    # L'origine : française seulement (une vieille langue par page, celle de la page), masquée ailleurs.
    bloc_origine = ""
    if origine:
        bloc_origine = ('<section class="bloc" id="origine" lang="fr"><h2>L’origine du mot</h2>'
                        f'<p>Forme ancienne : <b>{e(origine["forme"])}</b>, datée de {e(origine["date"])} — '
                        f'« {e(origine["glose"])} ».</p><p class="date">Source : {e(origine["source"])}</p></section>')

    titre_seo = f"{x['mot'][fr]} : définition, traduction et questions | Lexique de voile"
    desc = re.sub(r"\s+", " ", x["def"][fr])[:155]
    url = f"{jsonld.SITE}/lexique/{cle}.html"
    ld = jsonld.bloc(
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Sailing More", "item": jsonld.SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Lexique de voile",
             "item": jsonld.SITE + "/lexique.html"},
            {"@type": "ListItem", "position": 3, "name": x["mot"][fr], "item": url}]},
        {"@type": "DefinedTerm", "@id": url, "name": x["mot"][fr], "description": x["def"][fr],
         "url": url, "inDefinedTermSet": {"@id": f"{jsonld.SITE}/lexique.html#lexique"},
         "inLanguage": "fr"})

    corps = (
        _liens_du_dossier(barre()) +
        '<main class="enveloppe">'
        f'<nav class="fil"><a id="l-retour" href="../index.html">← Sailing More</a>'
        f'<a id="l-lexique" href="../lexique.html">Lexique</a>'
        f'<a id="lien-theme" href="{e(url_theme)}">{e(theme["nom"][fr])}</a></nav>'
        f'<h1 id="titre">{e(x["mot"][fr])}</h1>'
        f'<p class="def-mot" id="def">{e(x["def"][fr])}</p>'
        + bloc_origine +
        '<section class="bloc"><h2 id="t-trad">Le mot dans six langues</h2>'
        '<table class="langues-mot">'
        + "".join(f'<tr><th>{e(NOMS_LANGUES[lg])}</th><td data-lg="{lg}" lang="{lg}">{e(x["mot"][lg])}</td></tr>'
                  for lg in LGS)
        + '</table></section>'
        '<section class="bloc"><h2 id="t-ou">Où l\'apprendre</h2>'
        f'<div id="zone-cours">{bloc_cours}</div></section>'
        '<section class="bloc"><h2 id="t-questions">Deux questions pour l\'apprendre</h2>'
        f'<div id="zone-q">{"".join(qhtml)}</div></section>'
        '<section class="bloc"><h2 id="t-stage">Un stage à réserver</h2>'
        f'<a class="stage-lien" id="lien-stage" href="../stages.html?q={quote(x["mot"][fr])}">Réserver un stage</a>'
        '</section>'
        '<section class="bloc voisins"><h2 id="t-voisins">Les mots de la même famille</h2>'
        f'<div class="termes">{voisins_html}</div></section>'
        f'<nav class="pas">{pas(prec, "prec")}{pas(suiv, "suiv")}</nav>'
        + retour_fiches +
        '</main>' + P.pied("../") +
        f'<script type="application/json" id="mot-donnees">{brut}</script>'
        "<script>" + JS + "</script>" + (trad_auto.BALISE % "../")
    )
    return tete_page.document(f"lexique/{cle}.html", titre_seo, desc, corps, donnees=ld,
                              verification=verification, css=feuille() + CSS_PLUS)


def _liens_du_dossier(html: str) -> str:
    """La barre du socle écrit des adresses de la racine : depuis `lexique/`, elles remontent d'un cran.

    Appliqué à la barre seule : les liens entre mots restent dans le dossier.
    """
    def remplace(m):
        url = m.group(1)
        if url.startswith(("/", "#", "http", "mailto:", "..")):
            return m.group(0)
        return 'href="../' + url + '"'
    return re.sub(r'href="([^"]*)"', remplace, html)


def ecrire_tout(site: Path, themes: list[dict]) -> tuple[int, int]:
    """Écrit une page par mot. Rend (nombre de pages, nombre de pages avec une phrase du cours)."""
    from lexique_page import ancre_cours, numero_chapitre, verification_posee  # noqa: PLC0415
    secs = sections(site)
    anciennes = origines()
    dossier = site / "lexique"
    dossier.mkdir(parents=True, exist_ok=True)
    # Tous les mots, dans l'ordre alphabétique français, pour les liens précédent/suivant.
    tous = [{"x": x, "theme": t} for t in themes for x in t["termes"]]
    tous.sort(key=lambda o: _nu(o["x"]["mot"]["fr"]))

    def court(o):
        return {"cle": o["x"]["cle"], "mot": o["x"]["mot"], "def": o["x"]["def"]}

    n_cours = 0
    for i, o in enumerate(tous):
        x, t = o["x"], o["theme"]
        voisins = [court(v) for v in tous if v["theme"]["cle"] == t["cle"] and v["x"]["cle"] != x["cle"]][:5]
        prefere = numero_chapitre().get(ancre_cours(t["cle"]), 1)
        ou = ou_est(x["mot"], secs, prefere)
        av = court(tous[i - 1]) if i else None
        ap = court(tous[i + 1]) if i + 1 < len(tous) else None
        cible = dossier / f"{x['cle']}.html"
        ancien = cible.read_text(encoding="utf-8") if cible.exists() else ""
        # le lien retour posé par `fiches_bateaux.py` reste en place d'une écriture à l'autre
        m = re.search(r"<!--fiches-bateaux-->.*?<!--/fiches-bateaux-->", ancien, re.S)
        html = page_mot(o, voisins, av, ap, ou, "../lexique.html#theme-" + t["cle"], anciennes.get(x["cle"]),
                        verification_posee(cible), m.group(0) if m else "")
        cible.write_text(html, encoding="utf-8")
        if ou.get("fr") and ou["fr"]["phrase"]:
            n_cours += 1
    return len(tous), n_cours


def ecrire_page(site: Path) -> str:
    """Le point d'entrée appelé par `accueil_site.py --site`, comme les autres pages du site."""
    from lexique_page import charger, themes_affichables  # noqa: PLC0415 (import circulaire)
    d = charger()
    n, avec = ecrire_tout(site, themes_affichables(d))
    return f"{n} page(s) de mot, {avec} avec une phrase du cours"
