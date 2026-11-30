# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Source unique de `site/geo-accueil.js` : consentement, position, pays/langue et carte Google.

Pourquoi un générateur (30/11/2026) : `geo-accueil.js` était écrit à la main dans `site/`, or
`publier_claude.py` n'envoie que `scripts/*.py` et les données — le fichier n'est jamais parti, il
répondait 404 en ligne et `window.smGeo` n'existait sur aucune page. `accueil_site.sortir_le_site`
l'écrit désormais à chaque reconstruction (il part ensuite avec les `*.js` du site).

La clé Google Maps est lue à la construction (`GOOGLE_MAPS_KEY`, même lecteur que les fiches de
ports) : aucun fichier source ne la contient, et elle n'est écrite que dans ce seul fichier produit.
Clé absente (ou SANS_GOOGLE=1) : les pages gardent leur tracé maison.

    python3 scripts/geo_accueil.py [dossier du site]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent

# iso2 : [iso3, code World Sailing, langue, sud, ouest, nord, est] — langue '' = pas de pré-remplissage.
# `site_blocks` n'a pas de table pays → langue (vérifié le 30/11/2026) : la table est ici, une fois.
PAYS = {
    "FR": ["FRA", "FRA", "fr", 41.3, -5.2, 51.1, 9.6], "CH": ["CHE", "SUI", "fr", 45.8, 5.95, 47.85, 10.5],
    "BE": ["BEL", "BEL", "fr", 49.5, 2.5, 51.5, 6.4], "DE": ["DEU", "GER", "de", 47.2, 5.9, 55.1, 15.0],
    "AT": ["AUT", "AUT", "de", 46.4, 9.5, 49.0, 17.2], "IT": ["ITA", "ITA", "it", 36.6, 6.6, 47.1, 18.5],
    "ES": ["ESP", "ESP", "es", 36.0, -9.4, 43.8, 4.4], "PT": ["PRT", "POR", "pt", 36.9, -9.6, 42.2, -6.2],
    "GB": ["GBR", "GBR", "en", 49.9, -8.2, 60.9, 1.8], "IE": ["IRL", "IRL", "en", 51.4, -10.5, 55.4, -6.0],
    "NL": ["NLD", "NED", "nl", 50.7, 3.3, 53.6, 7.2], "DK": ["DNK", "DEN", "da", 54.5, 8.0, 57.8, 12.7],
    "SE": ["SWE", "SWE", "sv", 55.3, 11.0, 69.1, 24.2], "NO": ["NOR", "NOR", "", 58.0, 4.5, 71.2, 31.0],
    "FI": ["FIN", "FIN", "", 59.8, 20.5, 70.1, 31.6], "GR": ["GRC", "GRE", "", 34.8, 19.4, 41.8, 28.3],
    "HR": ["HRV", "CRO", "", 42.4, 13.4, 46.6, 19.5], "TR": ["TUR", "TUR", "tr", 36.0, 26.0, 42.1, 44.8],
    "US": ["USA", "USA", "en", 24.5, -125, 49.4, -66.9],
}

# Villes repères (lat, lon). Le pays est celui de la ville la plus proche : les rectangles seuls
# plaçaient Lugrin en Suisse et Strasbourg en Allemagne. Serré le long des frontières françaises.
VILLES = {
    "FR": "46.40,6.59 46.37,6.48 46.19,6.23 46.14,6.08 45.90,6.12 45.92,6.87 46.33,6.06 46.90,6.35 47.24,6.02 47.50,7.45 "
          "47.64,6.86 47.75,7.34 48.08,7.36 48.58,7.75 49.04,7.95 49.11,7.07 49.12,6.18 49.36,6.16 49.52,5.76 49.70,4.94 "
          "50.28,3.97 50.36,3.52 50.63,3.06 50.72,3.16 51.03,2.38 50.95,1.86 49.49,0.11 49.65,-1.62 48.39,-4.49 47.66,-2.76 "
          "47.22,-1.55 46.16,-1.15 44.84,-0.58 43.48,-1.56 43.23,0.07 42.70,2.89 42.52,3.11 43.30,5.37 43.12,5.93 43.70,7.27 "
          "43.78,7.50 44.56,6.50 45.19,5.72 45.76,4.84 47.32,5.04 48.86,2.35 47.90,1.90 45.83,1.26 45.78,3.08 43.60,1.44 "
          "43.61,3.88 41.93,8.74 42.70,9.45 41.39,9.16",
    "CH": "46.20,6.14 46.38,6.24 46.51,6.50 46.52,6.63 46.46,6.84 46.43,6.92 46.39,6.89 46.23,7.36 46.10,7.07 46.29,7.88 "
          "46.80,7.15 46.99,6.93 47.10,6.83 47.42,7.00 47.56,7.59 46.95,7.45 47.37,8.54 47.05,8.31 47.42,9.37 47.70,8.63 "
          "46.85,9.53 46.50,9.84 46.17,8.80 46.00,8.95 45.87,8.98",
    "DE": "47.59,7.65 48.00,7.85 48.57,7.82 49.01,8.40 49.23,7.00 49.75,6.64 50.78,6.08 51.23,6.78 53.55,9.99 53.08,8.80 "
          "54.32,10.14 54.09,12.14 52.52,13.40 51.05,13.74 49.45,11.08 48.14,11.58 47.66,9.18 47.65,9.48 47.55,10.70 "
          "47.86,12.12 50.11,8.68 51.34,12.37 52.37,9.73 54.78,9.44 53.37,7.21",
    "IT": "45.74,7.32 45.80,6.97 45.07,7.69 44.39,7.55 43.82,7.61 43.89,8.04 44.41,8.93 45.46,9.19 45.81,9.08 45.92,8.55 "
          "46.07,11.12 46.50,11.35 45.65,13.78 45.44,12.32 43.77,11.25 41.90,12.50 40.85,14.27 41.12,16.87 38.12,13.36 "
          "37.50,15.09 39.22,9.12 40.92,9.50 43.62,13.51",
    "ES": "43.34,-1.79 43.32,-1.98 43.26,-2.93 43.37,-8.40 42.24,-8.72 40.42,-3.70 41.65,-0.89 42.43,2.87 42.27,2.96 "
          "41.39,2.17 39.47,-0.38 36.72,-4.42 36.53,-6.29 37.39,-5.98 38.88,-6.97 39.57,2.65 39.89,4.26 38.91,1.43",
    "PT": "41.15,-8.61 41.69,-8.83 38.72,-9.14 37.02,-7.93 37.10,-8.67 40.21,-8.43 41.80,-6.76 38.57,-7.91",
    "BE": "51.22,4.40 51.23,2.92 51.05,3.72 50.85,4.35 50.83,3.26 50.61,3.39 50.45,3.95 50.41,4.44 50.47,4.87 50.63,5.57 "
          "49.68,5.82 50.00,5.00",
    "NL": "52.37,4.90 51.92,4.48 51.44,3.57 50.85,5.69 51.44,5.47 51.98,5.91 53.22,6.57 53.20,5.80 52.22,6.89",
    "AT": "47.50,9.75 47.27,11.39 47.81,13.04 48.31,14.29 48.21,16.37 47.07,15.44 46.62,14.31 46.84,12.77",
    "GB": "51.51,-0.13 50.91,-1.40 50.37,-4.14 51.48,-3.18 53.41,-2.98 54.60,-5.93 55.86,-4.25 57.15,-2.09 52.63,1.30",
    "IE": "53.35,-6.26 51.90,-8.47 53.27,-9.05 54.27,-8.47",
    "DK": "55.68,12.57 56.16,10.20 57.05,9.92 55.40,10.39 55.47,8.45",
    "SE": "59.33,18.07 57.71,11.97 55.61,13.00 56.16,15.59 63.83,20.26",
    "NO": "59.91,10.75 58.15,8.00 60.39,5.32 63.43,10.40 69.65,18.96",
    "FI": "60.17,24.94 60.45,22.27 63.10,21.62 65.01,25.47",
    "GR": "37.98,23.73 40.64,22.94 39.62,19.92 36.43,28.22 35.34,25.13",
    "HR": "45.81,15.98 45.33,14.44 44.87,13.85 44.12,15.23 43.51,16.44 42.65,18.09",
    "TR": "41.01,28.98 38.42,27.14 37.03,27.43 36.62,29.12 36.89,30.70",
    "US": "40.71,-74.01 42.36,-71.06 25.76,-80.19 37.77,-122.42 41.88,-87.63 47.61,-122.33 32.72,-117.16 29.76,-95.37",
}

TEXTES = {
    "fr": {"t": "Utiliser votre position ?", "p": "Si vous acceptez : le site déduit votre pays et votre langue pour pré-remplir les filtres et centre les cartes à 100 km autour de vous. Votre position reste dans ce navigateur, le site ne l’enregistre pas ailleurs. Les cartes sont alors affichées par Google Maps : Google reçoit votre adresse IP et la zone de carte affichée, et peut déposer des cookies. Si vous refusez, rien ne change : cartes simples du site, aucun appel à Google Maps.", "o": "Accepter", "n": "Non merci", "r": "Revoir mon choix (position et cartes Google)"},
    "en": {"t": "Use your location?", "p": "If you accept: the site works out your country and language to pre-fill the filters and centres the maps 100 km around you. Your position stays in this browser; the site does not store it elsewhere. Maps are then shown by Google Maps: Google receives your IP address and the map area displayed, and may set cookies. If you decline, nothing changes: the site’s own simple maps, no call to Google Maps.", "o": "Accept", "n": "No thanks", "r": "Change my choice (location and Google maps)"},
    "de": {"t": "Ihren Standort verwenden?", "p": "Wenn Sie zustimmen: Die Seite leitet Land und Sprache ab, füllt die Filter vor und zentriert die Karten auf 100 km um Sie. Der Standort bleibt in diesem Browser; die Seite speichert ihn nirgendwo sonst. Die Karten kommen dann von Google Maps: Google erhält Ihre IP-Adresse und den angezeigten Kartenausschnitt und kann Cookies setzen. Wenn Sie ablehnen, ändert sich nichts: einfache Karten der Seite, kein Aufruf von Google Maps.", "o": "Zustimmen", "n": "Nein danke", "r": "Auswahl ändern (Standort und Google-Karten)"},
    "it": {"t": "Usare la tua posizione?", "p": "Se accetti: il sito ricava paese e lingua per precompilare i filtri e centra le mappe a 100 km da te. La posizione resta in questo browser; il sito non la salva altrove. Le mappe sono allora mostrate da Google Maps: Google riceve il tuo indirizzo IP e l’area di mappa visualizzata e può installare cookie. Se rifiuti, non cambia nulla: mappe semplici del sito, nessuna chiamata a Google Maps.", "o": "Accetta", "n": "No grazie", "r": "Rivedi la mia scelta (posizione e mappe Google)"},
    "es": {"t": "¿Usar tu ubicación?", "p": "Si aceptas: el sitio deduce tu país y tu idioma para rellenar los filtros y centra los mapas a 100 km de ti. La ubicación se queda en este navegador; el sitio no la guarda en otro lugar. Entonces los mapas los muestra Google Maps: Google recibe tu dirección IP y la zona del mapa que se ve, y puede instalar cookies. Si rechazas, no cambia nada: mapas sencillos del sitio, ninguna llamada a Google Maps.", "o": "Aceptar", "n": "No, gracias", "r": "Cambiar mi elección (ubicación y mapas de Google)"},
    "pt": {"t": "Usar a tua localização?", "p": "Se aceitares: o site deduz o teu país e a tua língua para preencher os filtros e centra os mapas a 100 km de ti. A localização fica neste navegador; o site não a guarda noutro sítio. Os mapas passam a ser mostrados pelo Google Maps: o Google recebe o teu endereço IP e a zona do mapa apresentada e pode instalar cookies. Se recusares, nada muda: mapas simples do site, nenhuma chamada ao Google Maps.", "o": "Aceitar", "n": "Não, obrigado", "r": "Rever a minha escolha (localização e mapas Google)"},
}

JS = r"""/* © 2026 Sailing More — tous droits réservés. All rights reserved. */
/* geo-accueil.js — produit par scripts/geo_accueil.py : ne pas modifier ici.
   UNE seule demande, à la première arrivée, pour toutes les pages à filtres ou à carte.
   - « Accepter » : navigator.geolocation (un geste, Safari/Firefox le permettent) et cartes Google.
   - Refus : retenu ; plus aucune demande, aucun message, aucun appel à Google, filtres inchangés.
   - Position arrondie à 0,01°, gardée dans ce navigateur (localStorage). Pays et langue déduits ici.
   smGeo.get() → {lat,lon,iso2,iso3,ioc,langue}|null ; smGeo.sur(fn) ; smGeo.cadre(km) ; smGeo.oublier().
   smCartes.sur(ok,ko) : ok() quand l'API Google Maps est prête, ko() si elle échoue.
   smCartes.nuage(el,cfg) : la carte Google à points, regroupés à moins de 44 px. */
(function(){
if(window.smGeo)return;
var P=__PAYS__,V=__VILLES__,T=__TEXTES__,CLEG=__CLE__;
function lg(){var l='fr';try{l=(window.smLangue?window.smLangue():document.documentElement.lang||'fr')}catch(e){}l=String(l).slice(0,2).toLowerCase();if(l==='bz')l='fr';return T[l]?l:'en'}
var CLE='sm_geo',CH='sm_geo_choix',ecoutes=[],cur=null,memoire='';
function choix(){try{return localStorage.getItem(CH)||memoire}catch(e){return memoire}}
function retient(v){memoire=v;try{localStorage.setItem(CH,v)}catch(e){}}
function pays(la,lo){
  var best='',bd=300,k,b,k2=Math.cos(la*Math.PI/180);
  for(k in V){b=P[k];if(!(la>=b[3]&&la<=b[5]&&lo>=b[4]&&lo<=b[6]))continue;
    V[k].split(' ').forEach(function(s){var c=s.split(','),dy=(c[0]-la)*111.32,dx=(c[1]-lo)*111.32*k2,d=Math.sqrt(dx*dx+dy*dy);if(d<bd){bd=d;best=k}})}
  if(!best){b=P.US;if(la>=b[3]&&la<=b[5]&&lo>=b[4]&&lo<=b[6])best='US'}
  return best;
}
function fabrique(la,lo){
  var i2=pays(la,lo),b=P[i2],l=b?b[2]:'';
  /* Suisse et Belgique : la langue dépend de la région (découpage grossier, le filtre reste modifiable) */
  if(i2==='CH')l=(la<46.55&&lo>8.4)?'it':(lo>7.15?'de':'fr');
  if(i2==='BE'&&la>50.75)l='nl';
  return {lat:la,lon:lo,iso2:i2,iso3:b?b[0]:'',ioc:b?b[1]:'',langue:l};
}
function lire(){try{var o=JSON.parse(localStorage.getItem(CLE)||'null');if(o&&typeof o.lat==='number'&&typeof o.lon==='number')return fabrique(o.lat,o.lon)}catch(e){}return null}
function dire(){ecoutes.slice().forEach(function(f){try{f(cur)}catch(e){if(window.console)console.error(e)}})}
function poser(la,lo){
  la=Math.round(la*100)/100;lo=Math.round(lo*100)/100;
  if(cur&&cur.lat===la&&cur.lon===lo)return;
  cur=fabrique(la,lo);
  try{localStorage.setItem(CLE,JSON.stringify({lat:la,lon:lo}))}catch(e){}
  dire();
}
function lancer(){
  if(!navigator.geolocation)return;
  navigator.geolocation.getCurrentPosition(function(p){poser(p.coords.latitude,p.coords.longitude)},function(){},{timeout:15000,maximumAge:600000});
}

/* ── Google Maps : API JavaScript (jamais d'iframe posée par le site), seulement après accord ── */
var etatG='',attente=[];
function echec(motif){
  if(etatG==='echec')return;etatG='echec';
  if(window.console)console.warn('Google Maps indisponible ('+motif+') : carte du site conservée.');
  attente.forEach(function(a){if(a.ko)try{a.ko()}catch(e){}});
}
function charger(){
  if(etatG||!CLEG||choix()!=='oui'||!attente.length)return;
  etatG='charge';
  window.__smGooglePret=function(){if(etatG==='echec')return;etatG='ok';attente.forEach(function(a){try{a.ok()}catch(e){if(window.console)console.error(e)}})};
  /* appelée par Google quand la clé est refusée, dont RefererNotAllowedMapError */
  window.gm_authFailure=function(){echec('clé refusée, voir RefererNotAllowedMapError dans la console')};
  var s=document.createElement('script');s.async=true;
  s.src='https://maps.googleapis.com/maps/api/js?key='+encodeURIComponent(CLEG)+'&v=weekly&loading=async&language='+lg()+'&callback=__smGooglePret';
  s.onerror=function(){echec('chargement impossible')};
  document.head.appendChild(s);
  setTimeout(function(){if(etatG==='charge')echec('délai dépassé')},15000);
}
function nuage(el,cfg){
  var g=google.maps,carte=new g.Map(el,{center:{lat:30,lng:5},zoom:2,mapTypeControl:false,streetViewControl:false,clickableIcons:false,gestureHandling:'cooperative',scaleControl:true});
  var pts=[],marques=[];
  function boite(l){var b=new g.LatLngBounds();l.forEach(function(p){b.extend({lat:+p.lat,lng:+p.lon})});return b}
  function dessine(){
    var b=carte.getBounds();if(!b)return;
    marques.forEach(function(m){m.setMap(null)});marques=[];
    var ech=256*Math.pow(2,carte.getZoom()),cases={},k;
    pts.forEach(function(p){
      if(!b.contains({lat:+p.lat,lng:+p.lon}))return;
      var s=Math.sin(Math.max(-85,Math.min(85,p.lat))*Math.PI/180);
      k=Math.floor((+p.lon+180)/360*ech/44)+','+Math.floor((0.5-Math.log((1+s)/(1-s))/(4*Math.PI))*ech/44);
      (cases[k]=cases[k]||[]).push(p);
    });
    Object.keys(cases).forEach(function(k){
      var l=cases[k],seul=l.length===1,la=0,lo=0;
      l.forEach(function(p){la+=+p.lat;lo+=+p.lon});
      var m=new g.Marker({map:carte,position:{lat:la/l.length,lng:lo/l.length},title:seul?l[0].label:String(l.length),
        label:seul?null:{text:String(l.length),color:'#fff',fontSize:'11px'},
        icon:{path:g.SymbolPath.CIRCLE,scale:seul?7:13,fillColor:seul?(l[0].champ?'#e8c468':'#e23a3e'):'#0f2438',
          fillOpacity:seul&&l[0].ap?0.5:0.95,strokeColor:seul?'#fff':'#e23a3e',strokeWeight:2}});
      m.addListener('click',function(){
        if(seul){if(cfg&&cfg.point)cfg.point(l[0]);return}
        var bb=boite(l),ne=bb.getNorthEast(),so=bb.getSouthWest();
        if(carte.getZoom()<16&&(ne.lat()-so.lat()+Math.abs(ne.lng()-so.lng())>0.005))carte.fitBounds(bb);
        else if(cfg&&cfg.groupe)cfg.groupe(l);
      });
      marques.push(m);
    });
  }
  carte.addListener('idle',dessine);
  return {
    montre:function(liste,cadrer){
      pts=liste;
      if(cadrer&&pts.length){
        if(pts.length===1){carte.setCenter({lat:+pts[0].lat,lng:+pts[0].lon});carte.setZoom(11)}
        else carte.fitBounds(boite(pts));
      }
      dessine();
    },
    zoomSur:function(lat,lon,km){
      var dl=(km||100)/111.32,dn=dl/Math.max(Math.cos(lat*Math.PI/180),.2);
      carte.fitBounds({south:lat-dl,north:lat+dl,west:lon-dn,east:lon+dn},0);
    }
  };
}
/* Un accord se retire aussi simplement qu'il se donne : ce bouton va sous chaque carte. */
function lienChoix(apres){
  if(!apres||document.getElementById('sm-geo-revoir'))return;
  var b=document.createElement('button');b.type='button';b.id='sm-geo-revoir';b.textContent=T[lg()].r;
  b.style.cssText='display:block;margin:.3rem 0;padding:.5rem 0;min-height:44px;background:none;border:0;color:#9db2c6;font:inherit;font-size:.75rem;text-decoration:underline;cursor:pointer';
  b.onclick=function(){window.smGeo.oublier();location.reload()};
  apres.parentNode.insertBefore(b,apres.nextSibling);
}
window.smCartes={
  sur:function(ok,ko){attente.push({ok:ok,ko:ko});if(etatG==='ok')ok();else if(etatG==='echec'){if(ko)ko()}else charger()},
  nuage:nuage,lienChoix:lienChoix
};

function encart(){
  var X=T[lg()],d=document.createElement('div');
  d.setAttribute('role','dialog');d.setAttribute('aria-labelledby','sm-geo-t');
  d.style.cssText='position:fixed;left:.75rem;right:.75rem;bottom:.75rem;z-index:9999;max-width:34rem;max-height:80vh;overflow:auto;margin:0 auto;background:#0f2433;color:#eaf2f7;border:1px solid rgba(157,178,199,.45);border-radius:12px;padding:1rem;box-shadow:0 6px 24px rgba(0,0,0,.4);font:15px/1.45 system-ui,sans-serif';
  d.innerHTML='<b id="sm-geo-t" style="display:block;font-size:1.05rem;margin-bottom:.35rem"></b><p style="margin:0 0 .8rem"></p><div style="display:flex;gap:.6rem;justify-content:flex-end"><button type="button" data-n style="min-height:44px;padding:0 1.1rem;border-radius:8px;border:1px solid rgba(157,178,199,.8);background:transparent;color:inherit;font:inherit;font-weight:700;cursor:pointer"></button><button type="button" data-o style="min-height:44px;padding:0 1.1rem;border-radius:8px;border:0;background:#2fb7a0;color:#06222a;font:inherit;font-weight:700;cursor:pointer"></button></div>';
  d.querySelector('b').textContent=X.t;d.querySelector('p').textContent=X.p;
  d.querySelector('[data-o]').textContent=X.o;d.querySelector('[data-n]').textContent=X.n;
  d.querySelector('[data-o]').onclick=function(){retient('oui');d.remove();poseLien();lancer();charger()};
  d.querySelector('[data-n]').onclick=function(){retient('non');d.remove();poseLien()};
  document.body.appendChild(d);d.querySelector('[data-o]').focus();
}
window.smGeo={
  get:function(){return cur},
  sur:function(f){ecoutes.push(f);if(cur)try{f(cur)}catch(e){}},
  cadre:function(km){km=km||100;if(!cur)return null;var dl=km/111.32,dn=dl/Math.max(Math.cos(cur.lat*Math.PI/180),.2);
    return {s:cur.lat-dl,n:cur.lat+dl,w:cur.lon-dn,e:cur.lon+dn}},
  oublier:function(){cur=null;memoire='';try{localStorage.removeItem(CLE);localStorage.removeItem(CH)}catch(e){}}
};
function poseLien(){lienChoix(document.querySelector('.carte-regates,#carte-wrap,.radar'))}
function demarrer(){
  var c=choix();
  if(c==='non'){poseLien();return}
  if(c==='oui'){
    poseLien();
    var o=lire();if(o){cur=o;setTimeout(dire,0)}
    charger();
    /* accord déjà donné : on rafraîchit sans encart si le navigateur le permet encore */
    if(!o)lancer();
    else if(navigator.permissions&&navigator.permissions.query){
      navigator.permissions.query({name:'geolocation'}).then(function(r){if(r.state==='granted')lancer()}).catch(function(){});
    }
    return;
  }
  encart();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',demarrer);else demarrer();
})();
"""


def js(cle: str | None = None) -> str:
    """Le fichier complet. `cle=None` : lue dans l'environnement (ou .env) au moment de construire."""
    if cle is None:
        from ports_fiches import cle_google  # un seul lecteur de la clé pour tout le site
        cle = cle_google()
    compact = {"ensure_ascii": False, "separators": (",", ":")}
    return (JS.replace("__PAYS__", json.dumps(PAYS, **compact))
              .replace("__VILLES__", json.dumps(VILLES, **compact))
              .replace("__TEXTES__", json.dumps(TEXTES, **compact))
              .replace("__CLE__", json.dumps(cle)))


def ecrire(dossier: Path, cle: str | None = None) -> str:
    texte = js(cle)
    Path(dossier).mkdir(parents=True, exist_ok=True)
    (Path(dossier) / "geo-accueil.js").write_text(texte, encoding="utf-8")
    avec = "sans" if ',CLEG="";' in texte else "avec"
    return f"geo-accueil.js écrit ({avec} clé Google Maps)"


if __name__ == "__main__":
    sys.path.insert(0, str(ICI))
    print(ecrire(Path(sys.argv[1]) if len(sys.argv) > 1 else ICI.parent / "projets/sailingmore/site"))
