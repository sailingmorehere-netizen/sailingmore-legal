# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Carte des épreuves — la brique commune aux pages `regates.html` et `stages.html`.

Une seule source : le CSS, le bloc HTML et le JS vivent ici, les deux pages les recopient (inline,
aucun fichier de plus à publier). La page fournit des points ; la carte fait le reste :

- fond : le tracé des côtes `scripts/carte_cotes.txt` s'il existe (voir `carte_cotes_gen.py`), sinon la
  grille de points `carte-monde.png` déjà publiée, plus un quadrillage tous les 30° ;
- pastilles de 12 px à l'écran mais zone de toucher de 44 px (rayon 22), quel que soit le zoom ;
- regroupement : des pastilles voisines (moins de 44 px à l'écran) deviennent un rond avec le nombre ;
  un toucher zoome, ou — si elles sont au même endroit — liste les épreuves ;
- clavier : les pastilles se tabulent, et le SVG lui-même (←, →, +, − au clavier) ;
- zoom (01/12/2026) : boutons − et +, molette, pincement, double-tap, glisser ; de 4° à 360° de large,
  ancré sous le curseur ou au milieu du pincement. `cadre()` (automatique) ne descend pas sous 24°.
  Tant que le visiteur n'a rien manipulé, ou à 360°, un doigt qui monte ou descend fait défiler la page ;
- nom lisible sur chaque pastille : « nom, lieu, date longue » (date dans la langue de la page).

Un point : {lat, lon, ap (position approximative), champ (mis en avant), label (nom accessible),
html (ligne affichée au toucher)}.
"""
from __future__ import annotations

import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
COTES = ICI / "carte_cotes.txt"

CSS = """
.carte-regates{margin:.8rem 0 .4rem;position:relative}
.carte-cadre{position:relative}
.carte-regates svg{display:block;width:100%;height:auto;aspect-ratio:2/1;background:#071c31;
  border:1px solid rgba(255,255,255,.09);touch-action:pan-y;user-select:none;-webkit-user-select:none}
.carte-regates svg.deplace{touch-action:none;cursor:grab}
.carte-regates .terre{fill:#16405f;stroke:#2f6a93;stroke-width:.6;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.carte-regates .grille{fill:none;stroke:#fff;stroke-opacity:.07;stroke-width:.5;vector-effect:non-scaling-stroke}
.carte-regates .pt{cursor:pointer;outline:none}
.carte-regates .pt .hit{fill:transparent}
.carte-regates .pt .dot{fill:#e23a3e;fill-opacity:.85;stroke:#fff;stroke-opacity:.9}
.carte-regates .pt.champ .dot{fill:#e8c468}
.carte-regates .pt.ap .dot{fill-opacity:.4}
.carte-regates .pt.groupe .dot{fill:#0f2438;stroke:#e23a3e;stroke-opacity:1}
.carte-regates .pt text{fill:#fff;text-anchor:middle;pointer-events:none;font-family:inherit}
.carte-regates .pt:hover .dot{fill:#e23a3e;stroke-width:2.4px;vector-effect:non-scaling-stroke}
.carte-regates .pt:hover text{fill:#fff}
.carte-regates .pt.sel .dot{fill:#fff}
.carte-regates .pt:focus-visible .hit{stroke:#fff;stroke-width:1.5;stroke-dasharray:4 3;vector-effect:non-scaling-stroke}
.carte-regates .pt.sel text{fill:#0a1a2b}
.carte-regates .carte-g{width:100%;height:min(70vh,26rem);border:1px solid rgba(255,255,255,.09);color:#111}
.carte-regates svg[hidden]{display:none}
.carte-zoom{position:absolute;z-index:2;top:.5rem;right:.5rem;display:flex;gap:.3rem}
.carte-g~.carte-zoom{right:auto;left:.5rem}
.carte-zoom button{min-width:44px;min-height:44px;background:#0f2438;color:#fff;border:1px solid rgba(255,255,255,.25);
  border-radius:3px;font:inherit;font-size:.72rem;cursor:pointer;padding:0 .7rem}
.carte-zoom .carte-z{font-size:1.25rem;padding:0}
.carte-zoom button:disabled{opacity:.35;cursor:default}
.carte-zoom button[hidden]{display:none}
.carte-info{min-height:2.6rem;margin:.5rem 0 0;font-size:.78rem;color:#9db2c6}
.carte-info b{color:#fff;font-weight:500}
.carte-info a{text-decoration:underline;text-decoration-color:rgba(226,58,62,.6);display:inline-block;padding:.35rem 0}
.carte-info ul{margin:.3rem 0 0;padding-left:1.1rem}
.carte-info li{margin:.15rem 0}
.carte-note{margin:.2rem 0 0;font-size:.72rem;color:#6f8598}
.carte-nom{position:absolute;z-index:4;transform:translate(-50%,-155%);background:#111318;color:#fff;border:1px solid rgba(255,255,255,.25);
  border-radius:3px;padding:.22rem .5rem;font-size:.78rem;line-height:1.2;max-width:16rem;text-align:center;pointer-events:none;
  box-shadow:0 2px 10px rgba(0,0,0,.45)}
.carte-nom[hidden]{display:none}
"""

# Variante D5 : la même feuille, seules les couleurs changent (valeurs reçues de la peau, jamais écrites
# ici). `CSS` reste celle des pages pas encore basculées.
_D5 = (
    ("background:#071c31;", "background:{blanc};"),
    ("border:1px solid rgba(255,255,255,.09);touch-action", "border:1px solid {filet};touch-action"),
    (".terre{fill:#16405f;stroke:#2f6a93;", ".terre{fill:{bande};stroke:{etiquette};"),
    (".grille{fill:none;stroke:#fff;", ".grille{fill:none;stroke:{encre};"),
    (".dot{fill:#e23a3e;fill-opacity:.85;stroke:#fff;", ".dot{fill:{bleu};fill-opacity:1;stroke:{blanc};"),
    (".champ .dot{fill:#e8c468}", ".champ .dot{fill:{encre}}"),
    (".groupe .dot{fill:#0f2438;stroke:#e23a3e;", ".groupe .dot{fill:{blanc};stroke:{bleu};"),
    (".pt text{fill:#fff;", ".pt text{fill:{encre};"),
    (".pt:hover .dot{fill:#e23a3e;stroke-width:2.4px;vector-effect:non-scaling-stroke}", ".pt:hover .dot{fill:{encre};stroke-width:2.4px;vector-effect:non-scaling-stroke}"),
    ("background:#111318;color:#fff;", "background:{encre};color:{blanc};"),
    (".pt:hover text{fill:#fff}", ".pt:hover text{fill:{blanc}}"),
    (".pt.sel .dot{fill:#fff}", ".pt.sel .dot{fill:{encre}}"),
    (".hit{stroke:#fff;", ".hit{stroke:{bleu};"),
    (".pt.sel text{fill:#0a1a2b}", ".pt.sel text{fill:{blanc}}"),
    ("border:1px solid rgba(255,255,255,.09);color:#111}", "border:1px solid {filet};color:{encre}}"),
    ("background:#0f2438;color:#fff;border:1px solid rgba(255,255,255,.25);", "background:{blanc};color:{encre};border:1.5px solid {filet};"),
    ("color:#9db2c6}", "color:{texte}}"),
    (".carte-info b{color:#fff;font-weight:500}", ".carte-info b{color:{encre};font-weight:700}"),
    ("text-decoration-color:rgba(226,58,62,.6);", "text-decoration-color:{bleu};"),
    ("color:#6f8598}", "color:{etiquette}}"),
)


def css_d5(valeurs: dict) -> str:
    """La feuille de la carte aux couleurs de la peau D5. Lève si `CSS` a changé sans que la table suive."""
    css = CSS
    for ancien, neuf in _D5:
        if ancien not in css:
            raise ValueError(f"carte_epreuves.css_d5 : motif absent de CSS : {ancien}")
        for nom, v in valeurs.items():
            neuf = neuf.replace("{" + nom + "}", v)
        css = css.replace(ancien, neuf)
    return css


# Textes : fr/de/en/it/es/pt. {n} = nombre sur la carte, {m} = nombre sans position, {t} = total.
TEXTES = {
    "fr": {"aide": "Touchez une pastille pour voir l'épreuve ; un rond numéroté regroupe plusieurs épreuves.",
           "ap": "position approximative (centre du pays)", "sans": "Aucune position à afficher.",
           "reset": "Tout voir", "zin": "Zoomer sur la carte", "zout": "Dézoomer la carte", "carte": "Carte", "titre": "Les épreuves sur la carte",
           "compte": "{n} sur la carte, {m} sans position (elles figurent dans la liste ci-dessous).",
           "groupe": "{n} épreuves à cet endroit", "plus": "et {n} autres"},
    "de": {"aide": "Punkt antippen, um die Veranstaltung zu sehen; ein nummerierter Kreis fasst mehrere zusammen.",
           "ap": "ungefähre Position (Landesmitte)", "sans": "Keine Position anzuzeigen.",
           "reset": "Alles zeigen", "zin": "Karte vergrößern", "zout": "Karte verkleinern", "carte": "Karte", "titre": "Die Veranstaltungen auf der Karte",
           "compte": "{n} auf der Karte, {m} ohne Position (sie stehen in der Liste unten).",
           "groupe": "{n} Veranstaltungen an diesem Ort", "plus": "und {n} weitere"},
    "en": {"aide": "Tap a dot to see the race; a numbered circle groups several races.",
           "ap": "approximate position (country centre)", "sans": "No position to show.",
           "reset": "Show all", "zin": "Zoom in on the map", "zout": "Zoom out of the map", "carte": "Map", "titre": "Races on the map",
           "compte": "{n} on the map, {m} without a position (they are in the list below).",
           "groupe": "{n} races at this place", "plus": "and {n} more"},
    "it": {"aide": "Tocca un punto per vedere la regata; un cerchio numerato ne raggruppa più d'una.",
           "ap": "posizione approssimativa (centro del paese)", "sans": "Nessuna posizione da mostrare.",
           "reset": "Mostra tutto", "zin": "Ingrandisci la mappa", "zout": "Riduci la mappa", "carte": "Mappa", "titre": "Le regate sulla mappa",
           "compte": "{n} sulla mappa, {m} senza posizione (sono nell'elenco qui sotto).",
           "groupe": "{n} regate in questo luogo", "plus": "e altre {n}"},
    "es": {"aide": "Toca un punto para ver la regata; un círculo numerado agrupa varias.",
           "ap": "posición aproximada (centro del país)", "sans": "Ninguna posición que mostrar.",
           "reset": "Ver todo", "zin": "Acercar el mapa", "zout": "Alejar el mapa", "carte": "Mapa", "titre": "Las regatas en el mapa",
           "compte": "{n} en el mapa, {m} sin posición (están en la lista de abajo).",
           "groupe": "{n} regatas en este lugar", "plus": "y {n} más"},
    "pt": {"aide": "Toca num ponto para ver a regata; um círculo numerado agrupa várias.",
           "ap": "posição aproximada (centro do país)", "sans": "Nenhuma posição a mostrar.",
           "reset": "Ver tudo", "zin": "Aproximar o mapa", "zout": "Afastar o mapa", "carte": "Mapa", "titre": "As regatas no mapa",
           "compte": "{n} no mapa, {m} sem posição (estão na lista abaixo).",
           "groupe": "{n} regatas neste local", "plus": "e mais {n}"},
}

GRILLE = ("M0 30H360M0 60H360M0 90H360M0 120H360M0 150H360"
          "M30 0V180M60 0V180M90 0V180M120 0V180M150 0V180M180 0V180M210 0V180M240 0V180"
          "M270 0V180M300 0V180M330 0V180")


def fond_svg() -> str:
    """Marque SVG du fond (repère x = lon + 180, y = 90 - lat) : côtes si le tracé existe, sinon la grille
    de points déjà publiée. Le quadrillage est toujours là : on lit une échelle (30° entre deux traits)."""
    grille = f'<path class="grille" d="{GRILLE}"/>'
    if COTES.exists():
        d = COTES.read_text(encoding="utf-8").strip()
        return f'<path class="terre" d="{d}"/>' + grille
    return ('<image href="carte-monde.png" x="0" y="0" width="360" height="180" preserveAspectRatio="none"/>'
            + grille)


def html(titre_id: str = "carte-titre") -> str:
    return ('<div class="carte-regates"><h2 id="' + titre_id + '" class="etiq">Les épreuves sur la carte</h2>'
            '<div class="carte-cadre">'
            '<svg id="carte-svg" viewBox="0 0 360 180" role="group" aria-label="Carte" tabindex="0"></svg>'
            '<div class="carte-zoom"><button class="carte-z" id="carte-moins" type="button" disabled>−</button>'
            '<button class="carte-z" id="carte-plus" type="button">+</button>'
            '<button class="carte-reset" id="carte-reset" type="button" hidden></button></div>'
            '<div class="carte-nom" hidden></div></div>'
            '<p class="carte-info" id="carte-info" role="status" aria-live="polite"></p>'
            '<p class="carte-note" id="carte-note"></p></div>')


JS = r"""
// ── Carte des épreuves (brique carte_epreuves.py). Repère : x = lon + 180, y = 90 - lat.
var CarteEpreuves = (function(){
  var NS = 'http://www.w3.org/2000/svg';
  var FOND = __FOND__;
  var TX = __TEXTES__;
  function creer(cfg){
    var C = {};
    // Textes dans la langue courante de la page (relue à chaque tracé : stages.html change de langue sans recharger).
    function maj(){
      var l = (document.documentElement.lang || 'fr').slice(0,2), b = TX[l] || TX.fr;
      var o = (cfg.textes && (cfg.textes[l] || cfg.textes.fr)) || {};
      C = {};
      for(var k in b) C[k] = o[k] || b[k];
    }
    maj();
    var svg = document.getElementById('carte-svg'), info = document.getElementById('carte-info');
    var note = document.getElementById('carte-note'), reset = document.getElementById('carte-reset');
    var moins = document.getElementById('carte-moins'), plus = document.getElementById('carte-plus');
    var pts = [], vue = {x:0, y:0, w:360, h:180}, groupes = [], total = 0, zoome = false, manuel = false, image = 0;
    function nomme(){
      svg.setAttribute('aria-label', C.carte); reset.textContent = C.reset;
      moins.setAttribute('aria-label', C.zout); plus.setAttribute('aria-label', C.zin);
    }
    nomme();
    function px(n){ var l = svg.getBoundingClientRect().width || 320; return n * vue.w / l; }
    function cadre(liste){
      var x0 = 0, y0 = 0, w = 360, h = 180;
      if(liste.length){
        var la = liste.map(function(e){return e.lat;}), lo = liste.map(function(e){return e.lon;});
        var mnLa = Math.min.apply(null,la), mxLa = Math.max.apply(null,la);
        var mnLo = Math.min.apply(null,lo), mxLo = Math.max.apply(null,lo);
        w = Math.max((mxLo - mnLo) * 1.3, 24); h = Math.max((mxLa - mnLa) * 1.3, 4);
        if(w < 2*h) w = 2*h; else h = w/2;
        if(w > 360){ w = 360; h = 180; }
        x0 = Math.min(Math.max((mnLo + mxLo)/2 + 180 - w/2, 0), 360 - w);
        y0 = Math.min(Math.max(90 - (mnLa + mxLa)/2 - h/2, 0), 180 - h);
      }
      return {x:x0, y:y0, w:w, h:h};
    }
    function el(nom, attrs){
      var n = document.createElementNS(NS, nom);
      for(var k in attrs) n.setAttribute(k, attrs[k]);
      return n;
    }
    function regroupe(){
      var cell = px(44), cases = {}, out = [];
      pts.forEach(function(e){
        var k = Math.floor((e.lon + 180) / cell) + ',' + Math.floor((90 - e.lat) / cell);
        (cases[k] = cases[k] || []).push(e);
      });
      for(var k in cases){
        var m = cases[k], sx = 0, sy = 0;
        m.forEach(function(e){ sx += e.lon + 180; sy += 90 - e.lat; });
        out.push({x: sx / m.length, y: sy / m.length, membres: m});
      }
      return out;
    }
    // Google Maps (geo-accueil.js : seulement après accord) ; le tracé ci-dessous reste le repli.
    var gm = null, boiteG = null, dernierZoom = null;
    function boutons(){
      reset.hidden = !zoome; moins.hidden = plus.hidden = !!gm;
      moins.disabled = vue.w >= 359.99; plus.disabled = vue.w <= 4.001;
      svg.classList.toggle('deplace', manuel && vue.w < 359.99);
    }
    function pose(){ svg.setAttribute('viewBox', vue.x + ' ' + vue.y + ' ' + vue.w + ' ' + vue.h); }
    function dessine(){
      boutons();
      if(gm) return;
      pose();
      var actif = document.activeElement, avait = actif !== svg && svg.contains(actif);
      if(!svg.querySelector('.grille')) svg.innerHTML = FOND;
      Array.prototype.forEach.call(svg.querySelectorAll('.pt'), function(x){ svg.removeChild(x); });
      var fond = svg.querySelector('image'); if(fond) fond.setAttribute('aria-hidden', 'true');
      groupes = regroupe();
      groupes.forEach(function(g, i){
        var seul = g.membres.length === 1, e = g.membres[0];
        var cls = 'pt' + (seul ? (e.champ ? ' champ' : '') + (e.ap ? ' ap' : '') : ' groupe');
        var n = el('g', {'class': cls, 'data-g': i, tabindex: 0, role: 'button',
          'aria-label': seul ? e.label : C.groupe.replace('{n}', g.membres.length),
          /* le survol lit `data-noms` : pour un rond numéroté, les noms des épreuves groupées
             (l'`aria-label` reste la phrase courte, sinon un lecteur d'écran débite trois titres) */
          'data-noms': seul ? e.label : g.membres.slice(0, 3).map(function(x){ return String(x.label).split(',')[0]; }).join(' · ')
            + (g.membres.length > 3 ? ' …' : '')});
        n.appendChild(el('circle', {'class': 'hit', cx: g.x, cy: g.y, r: px(22)}));
        n.appendChild(el('circle', {'class': 'dot', cx: g.x, cy: g.y, r: px(seul ? 6 : 11), 'stroke-width': px(1.5)}));
        if(!seul){
          var t = el('text', {x: g.x, y: g.y, dy: '.35em', 'font-size': px(11), 'aria-hidden': 'true'});
          t.textContent = g.membres.length;
          n.appendChild(t);
        }
        svg.appendChild(n);
      });
      if(avait) svg.focus({preventScroll: true});
    }
    // Zoom manuel : facteur f autour du point a (repère de la carte), puis déplacement de (dx, dy).
    function bouge(f, a, dx, dy){
      var w = Math.min(360, Math.max(vue.w * f, Math.min(4, vue.w))), k = w / vue.w, h = w / 2;
      var x = Math.min(Math.max(a.x - (a.x - vue.x) * k - (dx || 0), 0), 360 - w);
      var y = Math.min(Math.max(a.y - (a.y - vue.y) * k - (dy || 0), 0), 180 - h);
      if(w === vue.w && x === vue.x && y === vue.y) return;
      vue = {x:x, y:y, w:w, h:h}; zoome = manuel = true; dernierZoom = null;
      pose(); boutons();
      if(k !== 1 && !image) image = requestAnimationFrame(function(){ image = 0; dessine(); });
    }
    function centre(){ return {x: vue.x + vue.w / 2, y: vue.y + vue.h / 2}; }
    function ancre(cx, cy){
      var r = svg.getBoundingClientRect();
      return {x: vue.x + (cx - r.left) / r.width * vue.w, y: vue.y + (cy - r.top) / r.height * vue.h};
    }
    moins.addEventListener('click', function(){ bouge(2, centre()); });
    plus.addEventListener('click', function(){ bouge(0.5, centre()); });
    svg.addEventListener('wheel', function(ev){
      ev.preventDefault();
      var d = ev.deltaY * (ev.deltaMode ? 16 : 1);
      bouge(Math.exp(Math.max(-120, Math.min(120, d)) * 0.003), ancre(ev.clientX, ev.clientY));
    }, {passive: false});
    var doigts = {}, glisse = false, tape = null;
    function capture(id){ try { svg.setPointerCapture(+id); } catch(x){} }
    svg.addEventListener('pointerdown', function(ev){
      if(ev.button) return;
      if(ev.isPrimary){ doigts = {}; glisse = false; }
      doigts[ev.pointerId] = {x: ev.clientX, y: ev.clientY};
      if(Object.keys(doigts).length > 1){ glisse = true; Object.keys(doigts).forEach(capture); }
    });
    svg.addEventListener('pointermove', function(ev){
      var d = doigts[ev.pointerId], ids = Object.keys(doigts);
      if(!d || ids.length > 2) return;
      if(ev.pointerType === 'mouse' && !ev.buttons){ delete doigts[ev.pointerId]; return; }
      var x = ev.clientX, y = ev.clientY, l = svg.getBoundingClientRect().width;
      if(!glisse){
        if(Math.abs(x - d.x) + Math.abs(y - d.y) < 8) return;
        glisse = true; capture(ev.pointerId);
      }
      if(ids.length === 1) bouge(1, centre(), (x - d.x) * vue.w / l, (y - d.y) * vue.w / l);
      else {
        var o = doigts[ids[0] == ev.pointerId ? ids[1] : ids[0]];
        bouge((Math.hypot(d.x - o.x, d.y - o.y) || 1) / (Math.hypot(x - o.x, y - o.y) || 1), ancre((d.x + o.x) / 2, (d.y + o.y) / 2));
        bouge(1, centre(), (x - d.x) / 2 * vue.w / l, (y - d.y) / 2 * vue.w / l);
      }
      d.x = x; d.y = y;
    });
    function leve(ev){ delete doigts[ev.pointerId]; }
    svg.addEventListener('pointerup', leve);
    svg.addEventListener('pointercancel', leve);
    // Deux doigts sur la carte : c'est un pincement, la page ne bouge pas.
    svg.addEventListener('touchmove', function(ev){ if(ev.touches.length > 1) ev.preventDefault(); }, {passive: false});
    function ligne(e){ return e.html; }
    function choisit(n){
      var g = groupes[parseInt(n.getAttribute('data-g'), 10)];
      if(!g) return;
      Array.prototype.forEach.call(svg.querySelectorAll('.sel'), function(x){ x.classList.remove('sel'); });
      n.classList.add('sel');
      var m = g.membres;
      if(m.length === 1){
        info.innerHTML = ligne(m[0]) + (m[0].ap ? ' <i>(' + C.ap + ')</i>' : '');
        return;
      }
      var c = cadre(m);
      // Zoom seulement s'il sépare quelque chose ; au même endroit, on liste.
      var etendue = Math.max.apply(null, m.map(function(e){return e.lon;})) - Math.min.apply(null, m.map(function(e){return e.lon;}))
        + Math.max.apply(null, m.map(function(e){return e.lat;})) - Math.min.apply(null, m.map(function(e){return e.lat;}));
      if(etendue > 0.05 && c.w < vue.w * 0.9){
        vue = c; zoome = true; dessine();
        info.textContent = C.aide;
        var b = svg.querySelector('.pt'); if(b) b.focus();
        return;
      }
      info.innerHTML = liste_groupe(m);
    }
    function liste_groupe(m){
      var s = '<b>' + C.groupe.replace('{n}', m.length) + '</b><ul>';
      m.slice(0, 8).forEach(function(e){ s += '<li>' + ligne(e) + '</li>'; });
      if(m.length > 8) s += '<li>' + C.plus.replace('{n}', m.length - 8) + '</li>';
      return s + '</ul>';
    }
    function sur(ev){ var n = ev.target; while(n && n !== svg){ if(n.classList && n.classList.contains('pt')) return n; n = n.parentNode; } return null; }
    svg.addEventListener('click', function(ev){
      if(glisse) return;
      if(tape && ev.timeStamp - tape.timeStamp < 350 && Math.abs(ev.clientX - tape.clientX) + Math.abs(ev.clientY - tape.clientY) < 30){
        tape = null; bouge(0.5, ancre(ev.clientX, ev.clientY)); return;
      }
      tape = ev;
      var n = sur(ev); if(n) choisit(n);
    });
    /* le survol : le nom de la chose sous le curseur, sans cliquer (souris et stylet) */
    var bulle = null, bulleQ = null;
    function bulleEl(){ if(!bulle) bulle = svg.parentNode ? svg.parentNode.querySelector('.carte-nom') : null; return bulle; }
    function survol(ev){
      var b = bulleEl(); if(!b) return;
      var n = sur(ev);
      /* au doigt, c'est le clic qui parle (la fiche sous la carte) : pas de bulle collée au doigt */
      if(!n || glisse || ev.pointerType === 'touch'){ b.hidden = true; bulleQ = null; return; }
      var t = n.getAttribute('data-noms') || n.getAttribute('aria-label') || '';
      if(!t){ b.hidden = true; bulleQ = null; return; }
      if(t !== bulleQ){ bulleQ = t; b.textContent = t; b.hidden = false; }
      var r = n.getBoundingClientRect(), p = (b.offsetParent || svg.parentNode).getBoundingClientRect();
      b.style.left = Math.round(r.left + r.width / 2 - p.left) + 'px';
      b.style.top = Math.round(r.top - p.top) + 'px';
    }
    svg.addEventListener('pointerover', survol);
    svg.addEventListener('pointermove', survol);
    svg.addEventListener('pointerleave', function(){ var b = bulleEl(); if(b) b.hidden = true; bulleQ = null; });
    svg.addEventListener('keydown', function(ev){
      if(ev.ctrlKey || ev.metaKey || ev.altKey) return;
      var t = {'+': [0.5, 0], '=': [0.5, 0], '-': [2, 0], '−': [2, 0], ArrowLeft: [1, 0.2], ArrowRight: [1, -0.2]}[ev.key];
      if(t){ ev.preventDefault(); bouge(t[0], centre(), t[1] * vue.w, 0); return; }
      if(ev.key === 'Enter' || ev.key === ' '){ var n = sur(ev); if(n){ ev.preventDefault(); choisit(n); } }
    });
    reset.addEventListener('click', function(){ vue = cadre(pts); zoome = manuel = false; dernierZoom = null; if(gm) gm.montre(pts, true); dessine(); info.textContent = C.aide; });
    if(window.smCartes) window.smCartes.sur(function(){
      boiteG = document.createElement('div'); boiteG.className = 'carte-g'; boiteG.id = 'carte-google';
      svg.parentNode.insertBefore(boiteG, svg); svg.setAttribute('hidden', '');
      gm = window.smCartes.nuage(boiteG, {
        point: function(e){ info.innerHTML = ligne(e) + (e.ap ? ' <i>(' + C.ap + ')</i>' : ''); },
        groupe: function(m){ info.innerHTML = liste_groupe(m); }
      });
      if(dernierZoom){ gm.montre(pts, false); gm.zoomSur(dernierZoom[0], dernierZoom[1], dernierZoom[2]); }
      else gm.montre(pts, true);
      dessine();
    }, function(){
      gm = null; if(boiteG){ boiteG.remove(); boiteG = null; }
      svg.removeAttribute('hidden');
      if(dernierZoom) api.zoomSur(dernierZoom[0], dernierZoom[1], dernierZoom[2]); else dessine();
    });
    var minuteur = null;
    window.addEventListener('resize', function(){ clearTimeout(minuteur); minuteur = setTimeout(dessine, 150); });
    var aZoome = false;
    var api = {
      // zoom sur la position du visiteur : 100 km autour (26/11/2026), une seule fois par page.
      zoomSur: function(lat, lon, km){
        km = km || 100;
        var dl = km / 111.32, w = Math.max(4 * dl, 2 * dl / Math.max(Math.cos(lat * Math.PI / 180), 0.2)), h = w / 2;
        vue = {x: Math.min(Math.max(lon + 180 - w / 2, 0), 360 - w), y: Math.min(Math.max(90 - lat - h / 2, 0), 180 - h), w: w, h: h};
        manuel = false; zoome = true; aZoome = true; dernierZoom = [lat, lon, km];
        if(gm) gm.zoomSur(lat, lon, km);
        dessine();
      },
      // liste = points affichables ; nTotal = nombre d'éléments de la liste sous la carte.
      montre: function(liste, nTotal){
        maj(); nomme();
        var h = document.getElementById('carte-titre'); if(h) h.textContent = C.titre;
        pts = liste; total = nTotal;
        vue = cadre(pts); zoome = manuel = false; dernierZoom = null;
        if(gm) gm.montre(pts, true);
        dessine();
        if(!aZoome && window.smGeo && window.smGeo.get()){ var g0 = window.smGeo.get(); api.zoomSur(g0.lat, g0.lon, 100); }
        info.textContent = pts.length ? C.aide : C.sans;
        note.textContent = C.compte.replace('{n}', pts.length).replace('{m}', Math.max(nTotal - pts.length, 0));
      },
      titre: C.carte
    };
    return api;
  }
  return {creer: creer};
})();
"""


def js() -> str:
    return (JS.replace("__FOND__", json.dumps(fond_svg()))
              .replace("__TEXTES__", json.dumps(TEXTES, ensure_ascii=False, separators=(",", ":"))))
