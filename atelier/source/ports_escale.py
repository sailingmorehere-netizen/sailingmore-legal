"""Le plan B d'escale : `ports/escale.html` + `ports/escale.json`.

Un marin dit d'où il part ; la page lui rend les ports atteignables, du plus proche au plus loin,
avec le cap, l'heure d'arrivée, ce qu'il y a autour, et un radar qui montre la situation d'un coup
d'œil. Rien n'est demandé au serveur : les données sont un fichier statique, la page calcule.

Trois principes d'ergonomie, tenus volontairement :
- on ne demande jamais des coordonnées : un nom de port, ou « autour de moi » ;
- le résultat s'affiche dès qu'un port est choisi, sans bouton à trouver ;
- les réglages qui ne servent pas à tout le monde (tirant d'eau, vitesse) sont repliés.

Ce que la page ne promet pas : la route. Distances orthodromiques, caps vrais ; caps, hauts-fonds et
zones interdites ne sont pas comptés.

    python3 scripts/ports_escale.py            # écrit dans projets/sailingmore/site/ports/
    python3 scripts/ports_escale.py --base X   # depuis une autre base (test)
"""
import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, "/opt/data/scripts")
import ports_fiches as pf  # mêmes noms de pays, même slug, même lecture des fiches

RACINE = Path("/opt/data")
SORTIE = RACINE / "projets/sailingmore/site/ports"

# Ce qu'on garde par port : de quoi calculer et de quoi décider d'y aller.
FLAGS = [("carburant", 1), ("eau", 2), ("cale", 4), ("shipchandler", 8),
         ("supermarché", 16), ("plage", 32)]


def construire(conn):
    alentours = pf.charger_alentours(conn)
    q = ("SELECT id, nom, pays, pays_nom, lat, lon, type, tags, nb, berths_emodnet FROM ports "
         "WHERE nom IS NOT NULL AND trim(nom)<>'' AND lat IS NOT NULL AND lon IS NOT NULL")
    lignes = []
    for pid, nom, pays, pays_nom, lat, lon, typ, tags, nb, berths in conn.execute(q):
        nom = pf.nom_utile(nom)
        if not nom:
            continue
        pys = pf.pays_fr(pays, pays_nom)
        al = alentours.get(pid, {})
        drapeau = 0
        for cat, bit in FLAGS:
            if cat in al:
                drapeau |= bit
        tirant = ""
        try:
            t = json.loads(tags) if tags else {}
            tirant = t.get("maxdraft") or t.get("depth") or ""
        except (ValueError, TypeError):
            pass
        lignes.append({
            "n": nom,
            "f": f"{pf.slugifier(nom + ' ' + pys)}-{pid}.html",
            "y": round(float(lat), 4),
            "x": round(float(lon), 4),
            "p": pys,
            "t": pf.TYPES.get(typ or "lieu", typ or ""),
            "d": str(tirant)[:6],
            "s": drapeau,
            "l": (al.get("lieu") or ("", 0, 0))[0][:40],
        })
    return lignes


PAGE = """<!doctype html>
<html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Où se mettre à l'abri ? Plan B d'escale — Sailing More</title>
<meta name="description" content="Dites d'où vous partez : les ports atteignables, classés par distance, avec cap, heure d'arrivée et ce qu'il y a autour (carburant, eau, cale, courses).">
<link rel="canonical" href="https://sailingmore.fr/ports/escale.html">
<meta name="theme-color" content="#0a1a2b">
<style>
*{box-sizing:border-box}
body{margin:0;background:#0a1a2b;color:#e8eef4;font:16px/1.55 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
a{color:#7fc4e8;text-decoration:none}a:hover{text-decoration:underline}
header{border-bottom:1px solid #17334d;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px}
header a.mark{font-weight:600;letter-spacing:.02em;color:#e8eef4}
header a.ret{font-size:13px;color:#8aa3b8}
main{max-width:760px;margin:0 auto;padding:26px 18px 70px}
h1{font-size:1.75em;line-height:1.2;margin:0 0 6px}
.sous{color:#9fb6c9;margin:0 0 22px}
.demande{background:#0d2033;border:1px solid #1d3b57;border-radius:10px;padding:16px}
label{display:block;font-size:13px;color:#9fb6c9;margin-bottom:6px}
input[type=search],input[type=number]{width:100%;padding:14px;background:#0a1a2b;border:1px solid #24506f;border-radius:8px;color:#e8eef4;font:inherit}
input[type=search]:focus,input[type=number]:focus{outline:none;border-color:#4f9ed4;box-shadow:0 0 0 3px rgba(79,158,212,.25)}
.ligne{display:flex;gap:10px;margin-top:10px;flex-wrap:wrap}
button{cursor:pointer;font:inherit;border-radius:8px;border:1px solid #24506f;background:#12304a;color:#e8eef4;padding:12px 16px}
button:hover{border-color:#4f9ed4}
button.prim{background:#2f7fb8;border-color:#2f7fb8;font-weight:600}
button.prim:hover{background:#3b8fc9}
button.ghost{background:transparent}
.puces{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.puce{border:1px solid #24506f;background:transparent;padding:8px 12px;border-radius:20px;font-size:14px;color:#cfe1ee}
.puce[aria-pressed=true]{background:#2f7fb8;border-color:#2f7fb8;color:#fff;font-weight:600}
details{margin-top:14px}
summary{cursor:pointer;color:#9fb6c9;font-size:14px}
.opt{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px}
@media(max-width:560px){.opt{grid-template-columns:1fr}}
.exemples{margin:18px 0 0;font-size:14px;color:#8aa3b8}
.exemples a{display:inline-block;margin-right:12px}
#zone{display:none;margin-top:22px}
#zone.on{display:block}
.radar{width:100%;max-width:420px;margin:0 auto;display:block;touch-action:manipulation}
.radar text{fill:#9fb6c9;font-size:11px;font-family:inherit}
.radar .ring{fill:none;stroke:#1d3b57;stroke-width:1}
.radar .axe{stroke:#14293d;stroke-width:1}
.radar .pt{fill:#7fc4e8;cursor:pointer}
.radar .pt.proche{fill:#ffd166}
.radar .moi{fill:#e8eef4}
.etat{color:#cfe1ee;margin:20px 0 8px;font-size:15px}
.res{list-style:none;padding:0;margin:0}
.res li{border:1px solid #14293d;border-radius:10px;padding:12px 14px;margin-bottom:10px;background:#0d2033}
.res .tete{display:flex;justify-content:space-between;align-items:baseline;gap:10px}
.res .nom{font-weight:600;font-size:1.05em}
.res .dist{font-variant-numeric:tabular-nums;color:#ffd166;font-weight:600;white-space:nowrap}
.res .meta{color:#9fb6c9;font-size:.9em;margin-top:2px}
.res .svc{margin-top:8px;display:flex;gap:6px;flex-wrap:wrap}
.res .svc span{font-size:12px;border:1px solid #24506f;border-radius:12px;padding:2px 9px;color:#8fd0a0}
.note{font-size:13px;color:#8aa3b8;margin-top:26px;border-top:1px solid #17334d;padding-top:14px}
</style>
</head><body>
<header><a class="mark" href="/ports.html">Sailing More · Ports du monde</a><a class="ret" href="/ports/index.html">Les fiches →</a></header>
<main>
<h1>Où se mettre à l'abri&nbsp;?</h1>
<p class="sous">Dites d'où vous partez. On vous donne les ports atteignables, du plus proche au plus loin, avec le cap, l'heure d'arrivée et ce qu'il y a autour.</p>

<div class="demande">
  <label for="q">Votre position, ou le port d'où vous partez</label>
  <input id="q" type="search" list="dp" placeholder="ex. Split, Brest, Meillerie…" autocomplete="off">
  <datalist id="dp"></datalist>
  <div class="ligne">
    <button class="prim" id="go" type="button">Chercher</button>
    <button class="ghost" id="moi" type="button">Autour de moi (position)</button>
  </div>
  <div class="puces" role="group" aria-label="Rayon de recherche">
    <button class="puce" data-r="5" aria-pressed="false">5 NM</button>
    <button class="puce" data-r="10" aria-pressed="false">10 NM</button>
    <button class="puce" data-r="20" aria-pressed="true">20 NM</button>
    <button class="puce" data-r="40" aria-pressed="false">40 NM</button>
    <button class="puce" data-r="80" aria-pressed="false">80 NM</button>
  </div>
  <details>
    <summary>Mon bateau (facultatif)</summary>
    <div class="opt">
      <div><label for="tirant">Tirant d'eau (m)</label><input id="tirant" type="number" step="0.1" min="0" placeholder="1,80"></div>
      <div><label for="vitesse">Vitesse (nœuds)</label><input id="vitesse" type="number" step="0.5" min="1" max="30" value="6"></div>
    </div>
  </details>
  <p class="exemples">Ou essayer : <a href="#" data-ex="46.52,6.63,Léman">le Léman</a>
    <a href="#" data-ex="43.30,5.37,Marseille">Marseille</a>
    <a href="#" data-ex="43.51,16.44,Split">Split</a>
    <a href="#" data-ex="48.39,-4.49,Brest">Brest</a></p>
</div>

<div id="zone">
  <div id="carte-google" hidden style="height:min(60vh,24rem);margin-bottom:14px;color:#111"></div>
  <svg class="radar" viewBox="0 0 320 320" role="img" aria-label="Les ports autour de votre position"><g id="g"></g></svg>
  <p class="etat" id="etat"></p>
  <ul class="res" id="res"></ul>
</div>

<p class="note">Distances orthodromiques, caps vrais : les caps, les hauts-fonds et les zones interdites ne sont
pas comptés. Ce plan ne remplace ni une carte marine ni le port le plus proche quand la météo se lève.
Les services indiqués sont ceux relevés autour du port, pas leur disponibilité.<br>
<a href="/ports/index.html">Toutes les fiches de ports</a> · <a href="/ports.html">La carte</a></p>
</main>
<script src="/geo-accueil.js"></script>
<script>
const SVC = [[1,'carburant'],[2,'eau'],[4,'cale'],[8,'accastillage'],[16,'courses'],[32,'plage']];
const CARD = ['nord','nord-est','est','sud-est','sud','sud-ouest','ouest','nord-ouest'];
const R = 3440.065;
const $ = id => document.getElementById(id);
const rad = d => d * Math.PI / 180;
let P = [], rayon = 20, centre = null;

function dist(a1,o1,a2,o2){
  const dp = rad(a2-a1), dl = rad(o2-o1);
  const h = Math.sin(dp/2)**2 + Math.cos(rad(a1))*Math.cos(rad(a2))*Math.sin(dl/2)**2;
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
}
function cap(a1,o1,a2,o2){
  const y = Math.sin(rad(o2-o1))*Math.cos(rad(a2));
  const x = Math.cos(rad(a1))*Math.sin(rad(a2)) - Math.sin(rad(a1))*Math.cos(rad(a2))*Math.cos(rad(o2-o1));
  return (Math.atan2(y,x)*180/Math.PI + 360) % 360;
}
function fmt(d){ return d < 1 ? Math.round(d*1000)+' m' : (d<10 ? d.toFixed(1).replace('.',',') : Math.round(d)) + ' NM'; }
function arrivee(h){ const t = new Date(Date.now()+h*3600e3);
  return t.getHours().toString().padStart(2,'0')+'h'+t.getMinutes().toString().padStart(2,'0'); }

function radar(trouve){
  const cx = 160, cy = 160, max = 132, ech = max / rayon;
  let s = '';
  [0.25, 0.5, 1].forEach(f => {
    s += '<circle class="ring" cx="'+cx+'" cy="'+cy+'" r="'+(max*f).toFixed(1)+'"/>';
    s += '<text x="'+(cx+3)+'" y="'+(cy-max*f+13)+'">'+(rayon*f).toFixed(0)+' NM</text>';
  });
  s += '<line class="axe" x1="'+cx+'" y1="'+(cy-max)+'" x2="'+cx+'" y2="'+(cy+max)+'"/>';
  s += '<line class="axe" x1="'+(cx-max)+'" y1="'+cy+'" x2="'+(cx+max)+'" y2="'+cy+'"/>';
  s += '<text x="'+(cx-4)+'" y="'+(cy-max-4)+'">N</text>';
  s += '<circle class="moi" cx="'+cx+'" cy="'+cy+'" r="4"/>';
  trouve.slice(0, 120).forEach(([d,p], i) => {
    const c = rad(cap(centre[0], centre[1], p.y, p.x));
    const x = cx + Math.sin(c)*d*ech, y = cy - Math.cos(c)*d*ech;
    s += '<circle class="pt'+(i===0?' proche':'')+'" cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="'+(i===0?5:3.2)+'" data-i="'+i+'"/>';
    if (i < 3) s += '<text x="'+(x+7).toFixed(1)+'" y="'+(y+4).toFixed(1)+'">'+p.n.slice(0,16)+'</text>';
  });
  $('g').innerHTML = s;
  $('g').querySelectorAll('.pt').forEach(e => e.addEventListener('click', () => {
    const li = document.getElementById('p' + e.dataset.i);
    if (li) li.scrollIntoView({behavior:'smooth', block:'center'});
  }));
}

function chercher(){
  if (!centre) { $('etat').textContent = 'Dites d’où vous partez : un nom de port, ou « autour de moi ».'; $('zone').classList.add('on'); return; }
  const v = parseFloat(($('vitesse').value||'6').replace(',','.')) || 6;
  const tirant = parseFloat(($('tirant').value||'').replace(',','.'));
  const trouve = [];
  for (const p of P) {
    if (Math.abs(p.y - centre[0]) > rayon/50 || Math.abs(p.x - centre[1]) > rayon/50) continue;
    const d = dist(centre[0], centre[1], p.y, p.x);
    if (d > rayon) continue;
    if (!isNaN(tirant) && p.d && parseFloat(p.d) < tirant) continue;
    trouve.push([d, p]);
  }
  trouve.sort((a,b) => a[0]-b[0]);
  $('zone').classList.add('on');
  $('etat').textContent = trouve.length
    ? trouve.length + ' port' + (trouve.length>1?'s':'') + ' dans ' + rayon + ' NM'
      + (isNaN(tirant) ? '' : ' · tirant ' + tirant.toFixed(2).replace('.',',') + ' m')
    : 'Aucun port dans ce rayon. Élargissez.';
  radar(trouve);
  derniers = trouve;
  poserG();
  if (CG) { CG.montre(ptsG(), !vueGeo); if (vueGeo) CG.zoomSur(vueGeo.lat, vueGeo.lon, 100); }
  $('res').innerHTML = trouve.slice(0, 40).map(([d,p], i) => {
    const c = cap(centre[0], centre[1], p.y, p.x);
    const svc = SVC.filter(([bit]) => p.s & bit).map(([,nom]) => '<span>'+nom+'</span>').join('');
    return '<li id="p'+i+'"><div class="tete"><a class="nom" href="/ports/'+p.f+'">'+p.n+'</a>'
      + '<span class="dist">'+fmt(d)+'</span></div>'
      + '<div class="meta">cap '+Math.round(c)+'° '+CARD[Math.round(c/45)%8]
      + ' · arrivée vers '+arrivee(d/v) + ' · ' + p.p + (p.l ? ' · près de ' + p.l : '') + '</div>'
      + (svc ? '<div class="svc">'+svc+'</div>' : '') + '</li>';
  }).join('');
}

function depuisTexte(t){
  const v = (t||'').trim().toLowerCase();
  if (!v) return null;
  const p = P.find(x => x.n.toLowerCase() === v) || P.find(x => (x.n + ' ' + x.l).toLowerCase().includes(v));
  return p ? [p.y, p.x] : null;
}

$('go').addEventListener('click', () => {
  const p = depuisTexte($('q').value);
  if (p) { centre = p; chercher(); }
  else { $('zone').classList.add('on'); $('etat').textContent = 'Port inconnu. Choisissez-le dans la liste, ou utilisez « Autour de moi ».'; }
});
$('q').addEventListener('change', () => { const p = depuisTexte($('q').value); if (p) { centre = p; chercher(); } });
$('moi').addEventListener('click', () => {
  if (!navigator.geolocation) { $('etat').textContent = 'Votre navigateur ne donne pas la position : tapez un nom de port.'; $('zone').classList.add('on'); return; }
  $('etat').textContent = 'Recherche de votre position…'; $('zone').classList.add('on');
  navigator.geolocation.getCurrentPosition(pos => {
    centre = [pos.coords.latitude, pos.coords.longitude];
    $('q').value = pos.coords.latitude.toFixed(3) + ', ' + pos.coords.longitude.toFixed(3);
    chercher();
  }, () => { $('etat').textContent = 'Position refusée : tapez un nom de port.'; }, {timeout: 8000});
});
document.querySelectorAll('.puce').forEach(b => b.addEventListener('click', () => {
  rayon = parseFloat(b.dataset.r);
  document.querySelectorAll('.puce').forEach(x => x.setAttribute('aria-pressed', x === b));
  if (centre) chercher();
}));
document.querySelectorAll('[data-ex]').forEach(a => a.addEventListener('click', e => {
  e.preventDefault();
  const parts = a.dataset.ex.split(',');
  centre = [parseFloat(parts[0]), parseFloat(parts[1])];
  $('q').value = parts[2];
  chercher();
}));
['tirant','vitesse'].forEach(id => $(id).addEventListener('change', () => { if (centre) chercher(); }));

/* Carte Google après accord ; le radar reste dessous et seul en cas de refus ou d'échec. */
let CG = null, GOK = false, derniers = [], vueGeo = null;
function poserG(){
  if (!GOK || CG || !centre) return;
  $('carte-google').hidden = false; $('zone').classList.add('on');
  document.querySelector('.radar').style.display = 'none';
  CG = window.smCartes.nuage($('carte-google'), {point: p => voirFiche(p.i), groupe: l => voirFiche(l[0].i)});
}
function ptsG(){
  const l = derniers.slice(0, 400).map(([d,p], i) => ({lat: p.y, lon: p.x, label: p.n + ' · ' + fmt(d), i}));
  if (centre) l.push({lat: centre[0], lon: centre[1], label: 'Départ', champ: true, i: -1});
  return l;
}
['go','moi'].forEach(id => $(id).addEventListener('click', () => { vueGeo = null; }));
$('q').addEventListener('input', () => { vueGeo = null; });
document.querySelectorAll('.puce,[data-ex]').forEach(e => e.addEventListener('click', () => { vueGeo = null; }, true));
const voirFiche = i => { const li = document.getElementById('p' + i); if (li) li.scrollIntoView({behavior:'smooth', block:'center'}); };
if (window.smCartes) window.smCartes.sur(() => { GOK = true; if (centre && P.length) chercher(); },
  () => { GOK = false; CG = null; $('carte-google').hidden = true; document.querySelector('.radar').style.display = ''; });
/* Position acceptée à l'arrivée : départ pré-rempli. « ?de=… » dans l'adresse et un choix déjà fait priment. */
if (window.smGeo) window.smGeo.sur(g => {
  if (centre || new URLSearchParams(location.search).get('de')) return;
  centre = [g.lat, g.lon]; vueGeo = g;
  $('q').value = g.lat.toFixed(2) + ', ' + g.lon.toFixed(2);
  if (P.length) chercher();
});

fetch('/ports/escale.json').then(r => r.json()).then(d => {
  P = d;
  const dp = $('dp'), vus = {};
  P.forEach(p => { const k = p.n.toLowerCase();
    if (!vus[k]) { vus[k] = 1; const o = document.createElement('option'); o.value = p.n; dp.appendChild(o); } });
  const p = depuisTexte(new URLSearchParams(location.search).get('de') || '');
  if (p) { centre = p; chercher(); }
  else if (vueGeo && centre) chercher();
}).catch(() => { $('etat').textContent = "Les ports n'ont pas pu être chargés."; });
</script>
</body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=str(pf.DB))
    a = ap.parse_args()
    conn = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    lignes = construire(conn)
    conn.close()
    if not lignes:
        sys.exit("aucun port pour la page d'escale")
    donnees = json.dumps(lignes, ensure_ascii=False, separators=(",", ":"))
    SORTIE.mkdir(parents=True, exist_ok=True)
    # Le fichier de données est à part : 15 000 ports en dur dans la page feraient 2,5 Mo à télécharger
    # avant le premier pixel, alors que la page elle-même tient en 9 Ko.
    (SORTIE / "escale.json").write_text(donnees, encoding="utf-8")
    (SORTIE / "escale.html").write_text(PAGE, encoding="utf-8")
    print(f"escale : {len(lignes)} ports, {(SORTIE / 'escale.html').stat().st_size / 1e3:.0f} Ko de page, "
          f"{(SORTIE / 'escale.json').stat().st_size / 1e6:.1f} Mo de données")


if __name__ == "__main__":
    main()
