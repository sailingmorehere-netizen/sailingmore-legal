#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Construit `team-building.html` (tâche 26) et porte ce que le comparatif partage avec elle.

Entrée : `projets/sailingmore/teambuilding.json` (écrit par `teambuilding_base.py` seul) ; le taux de
change vient de `stages.json`, comme pour les stages.
Sortie : `team-building.html` dans le dossier du site (appelé par `accueil_site`).
Les cartes sont écrites en HTML (lisibles sans JavaScript) ; le script traduit, filtre et, quand
`geo-accueil.js` connaît la position (accord du visiteur), dessine le bloc « le plus proche ».
Les `note` de la base sont des notes de relevé : elles ne sont jamais publiées.

    python3 scripts/teambuilding_page.py
"""
from __future__ import annotations

import html as H
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stages_page as SP  # noqa: E402
import comparatif_stages_page as CS  # noqa: E402  (même gabarit D5 que le comparatif des stages)
import teambuilding_textes as TX  # noqa: E402

PAGE = "team-building.html"
BASE = SP.ICI / "projets/sailingmore/teambuilding.json"
LANGUES = TX.LANGUES

# Position approximative de la ville citée (degrés). Une zone ou « divers sites » n'a pas de position :
# l'offre reste dans la liste et n'entre jamais dans « le plus proche ».
POSITIONS = {
    "Ploeren": (47.66, -2.87), "La Trinité-sur-Mer": (47.59, -3.03), "Lorient": (47.75, -3.37),
    "Golfe de Saint-Tropez": (43.27, 6.64), "Cavalaire-sur-Mer": (43.17, 6.53), "Marseille": (43.30, 5.37),
    "Saint-Raphaël": (43.43, 6.77), "Portsmouth": (50.80, -1.09), "Southampton": (50.90, -1.40),
    "Cowes": (50.76, -1.30), "Solent": (50.78, -1.30), "Warnemünde": (54.18, 12.09),
    "Timmendorf (île de Poel)": (53.99, 11.38), "Hambourg": (53.55, 9.99), "Rostock": (54.09, 12.13),
    "Travemünde": (53.96, 10.87), "Berlin": (52.52, 13.40), "Harlingen": (53.17, 5.42),
    "Harlingen et autres ports": (53.17, 5.42), "Nieuport": (51.13, 2.75),
    "Malcesine (lac de Garde)": (45.76, 10.81), "Gênes": (44.41, 8.93), "La Spezia": (44.10, 9.82),
    "Barcelone": (41.39, 2.17), "S'Arenal (Majorque)": (39.50, 2.75), "Split": (43.51, 16.44),
    "Split et autres bases": (43.51, 16.44), "Sandhamn": (59.29, 18.91), "Middelfart": (55.51, 9.73),
    "Gdańsk": (54.35, 18.65), "Vaxholm": (59.40, 18.33),
    "Zadar": (44.12, 15.23), "Izola": (45.54, 13.66), "Tegernsee": (47.71, 11.76), "Gmunden": (47.92, 13.80),
    "Bandol": (43.14, 5.75), "Réservoir Queen Mary": (51.41, -0.46), "Baltimore": (51.48, -9.37),
    "Oslo": (59.91, 10.75), "Tallinn": (59.44, 24.75), "Lisbonne": (38.72, -9.14),
    "Toulon": (43.12, 5.93), "Alicante": (38.35, -0.48), "Vigo": (42.24, -8.72), "Sada": (43.35, -8.25),
    "Saint-Sébastien": (43.32, -1.98), "Stintino": (40.94, 8.23), "Göteborg": (57.71, 11.97), "Zurich": (47.37, 8.54),
    "Port Hamble": (50.86, -1.31),
    "Auray": (47.67, -2.98),
    "Golfe du Morbihan": (47.58, -2.83),
    "Palma de Majorque": (39.57, 2.65),
    "Klaipėda": (55.71, 21.13),
    "Tivat": (42.43, 18.7),
    "Baiona": (42.12, -8.85),
    "Valence": (39.47, -0.38),
    "Helsinki": (60.17, 24.94), "Saltsjöbaden": (59.28, 18.31), "Trondheim": (63.43, 10.39),
    "Kiel": (54.32, 10.14), "Balatonboglár": (46.78, 17.65), "Venise": (45.44, 12.33),
    "Brouwershaven": (51.73, 3.91), "Muiden": (52.33, 5.07),
    "Lac de Thoune": (46.69, 7.7),
}


def charger() -> dict:
    return json.loads(BASE.read_text(encoding="utf-8"))


def e(s) -> str:
    return H.escape(str(s), quote=True)


def t(cle: str, balise: str = "span", sub=(), attrs: str = "") -> str:
    """Un texte traduisible : français écrit dans la page, clé et variables pour le script."""
    texte = TX.T["fr"][cle]
    for i, v in enumerate(sub):
        texte = texte.replace("{%d}" % i, str(v))
    s = f' data-sub="{e("|".join(str(v) for v in sub))}"' if sub else ""
    return f'<{balise}{attrs} data-t="{e(cle)}"{s}>{e(texte)}</{balise}>'


def titre_offre(o: dict, balise: str = "span") -> str:
    cle = "o:" + o["cle"]
    # Une offre ajoutée sans traduction affiche le nom du prestataire, jamais du français sous une autre langue.
    return t(cle, balise) if cle in TX.T["fr"] else f"<{balise}>{e(o['prestataire'])}</{balise}>"


def lieu(valeur: str) -> str:
    """Pays ou lieu : traduit s'il a une traduction, sinon nom propre tel quel."""
    return t("l:" + valeur) if "l:" + valeur in TX.T["fr"] else f"<span>{e(valeur)}</span>"


def duree(o: dict) -> str:
    j = int(o.get("duree_jours") or 0)
    return t("d_nd") if not j else t("d_un" if j == 1 else "d_plus", sub=(j,))


def groupe(o: dict) -> str:
    a, b = int(o.get("groupe_min") or 0), int(o.get("groupe_max") or 0)
    if a and b:
        return t("g_ab", sub=(a, b))
    if a:
        return t("g_min", sub=(a,))
    return t("g_max", sub=(b,)) if b else t("g_nd")


def montant(o: dict) -> str:
    return f'{o["prix"]:,.0f}'.replace(",", " ") + " " + {"EUR": "€", "GBP": "£"}.get(o["devise"], o["devise"])


def prix(o: dict) -> str:
    """Le prix tel que publié, avec ce qu'il couvre. Sans prix publié : « sur devis », jamais 0."""
    if not o.get("prix_publie"):
        return t("devis")
    morceaux = ([t("des")] if o.get("prix_a_partir") else []) + [f"<b>{e(montant(o))}</b>", t("u_" + o["prix_unite"])]
    morceaux.append(t("taxe_" + (o.get("prix_taxe") or "nd")))
    return " ".join(morceaux)


def attributs(o: dict) -> str:
    """Les quatre critères de recherche, lus par le script."""
    mois = ",".join(str(m) for m in o.get("mois") or [])
    return (f'data-pays="{e(o["pays"])}" data-gmin="{int(o.get("groupe_min") or 0)}" '
            f'data-gmax="{int(o.get("groupe_max") or 0)}" data-j="{int(o.get("duree_jours") or 0)}" data-mois="{mois}"')


def filtres(offres: list[dict]) -> str:
    pays = sorted({o["pays"] for o in offres})
    jours = sorted({int(o["duree_jours"]) for o in offres if o.get("duree_jours")})

    def tous():
        return t("tous", "option", attrs=' value=""')

    def champ(cle, interieur):
        return f"<label>{t(cle)}{interieur}</label>"

    return ('<section class="filtres">'
            + champ("f_pays", '<select id="f-pays">' + tous() + "".join(
                t("l:" + p, "option", attrs=f' value="{e(p)}"') if "l:" + p in TX.T["fr"]
                else f'<option value="{e(p)}">{e(p)}</option>' for p in pays) + "</select>")
            + champ("f_taille", '<input id="f-taille" type="number" min="1" step="1" inputmode="numeric">')
            + champ("f_duree", '<select id="f-duree">' + tous() + "".join(
                t("d_un" if j == 1 else "d_plus", "option", sub=(j,), attrs=f' value="{j}"') for j in jours) + "</select>")
            + champ("f_mois", '<select id="f-mois">' + tous() + "".join(
                f'<option value="{i}" data-m="{i}">{m}</option>' for i, m in enumerate(
                    "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(), 1))
                + "</select>")
            + "</section>" + t("note_filtres", "p", attrs=' class="note-f"'))


CSS = """
input{background:#fff;color:#0b1220;border:1px solid #8a93ab;border-radius:9px;padding:.5rem .55rem;font:inherit;font-size:.92rem;min-width:0}
select,input{min-height:44px}
.note-f{color:#475067;font-size:.82rem;margin:-.4rem 0 .9rem}
body .page .une-a b,body .page .une-a span{color:inherit}
.cartes{display:grid;grid-template-columns:repeat(auto-fill,minmax(17rem,1fr));gap:.8rem}
.carte-tb{background:#fff;border:1px solid #dde2ee;border-radius:8px;padding:.9rem 1rem;display:flex;flex-direction:column;gap:.35rem}
.carte-tb[hidden],tr[hidden]{display:none}
body .page .carte-tb h3{margin:0;font-size:1rem;line-height:1.3}
.carte-tb p{margin:0;font-size:.88rem}
.carte-tb .qui,.carte-tb .quand{color:#475067}
.carte-tb .voir{margin-top:auto;padding-top:.4rem}
.carte-tb .voir a{display:inline-block;min-height:44px;line-height:44px;color:#1c46ff;font-weight:700;text-decoration:none}
"""

JS = r"""
var D=JSON.parse(document.getElementById('donnees').textContent),U=D.t,L='fr',POS=null;
function connue(l){if(l==='bzh'||l==='auto')return 'fr';return U[l]?l:'en'}
function tr(k,sub){var s=U[L][k];if(s==null)s=U.fr[k];if(sub)sub.split('|').forEach(function(v,i){s=s.split('{'+i+'}').join(v)});return s}
function val(i){var x=document.getElementById(i);return x?x.value:''}
var R=[].slice.call(document.querySelectorAll('[data-offre]'));
function passe(r){
  var p=val('f-pays'),n=parseInt(val('f-taille'),10),j=val('f-duree'),m=val('f-mois'),
      a=+r.getAttribute('data-gmin'),b=+r.getAttribute('data-gmax'),ms=r.getAttribute('data-mois');
  /* Taille et mois non publiés : l'offre reste, sa carte le dit. Une durée choisie ne garde que les durées publiées. */
  return (!p||r.getAttribute('data-pays')===p)&&(!(n>0)||((!a||n>=a)&&(!b||n<=b)))
    &&(!j||r.getAttribute('data-j')===j)&&(!m||!ms||ms.split(',').indexOf(m)>=0);
}
function km(a,b,c,d){var r=Math.PI/180,x=Math.sin((c-a)*r/2),y=Math.sin((d-b)*r/2);
  return 12742*Math.asin(Math.sqrt(x*x+Math.cos(a*r)*Math.cos(c*r)*y*y))}
function proches(){
  var u=document.getElementById('une');if(!u)return;
  var l=[],vus={},g=document.getElementById('une-g');
  if(POS)l=R.filter(function(r){return !r.hidden&&r.hasAttribute('data-lat')}).map(function(r){
    return [km(POS.lat,POS.lon,+r.getAttribute('data-lat'),+r.getAttribute('data-lon')),r]})
    .sort(function(a,b){return a[0]-b[0]})
    .filter(function(x){var k=x[1].getAttribute('data-qui');if(vus[k])return false;vus[k]=1;return true}).slice(0,5);
  u.hidden=!l.length;g.textContent='';
  var ol=document.createElement('ol');ol.className='une-l';
  function el(tag,cl,txt){var n=document.createElement(tag);n.className=cl;if(txt!=null)n.textContent=txt;return n}
  l.forEach(function(x,i){
    var r=x[1],src=r.querySelector('.voir a'),a=el('a',i?'':'une-a'),bloc=el('span','');
    a.href=src.href;a.rel=src.rel;a.target='_blank';
    a.appendChild(el('span','une-d',Math.round(x[0]).toLocaleString(L)+' km'));
    bloc.appendChild(el('span','une-t',r.querySelector('h3').textContent));
    bloc.appendChild(el('span','une-i',r.querySelector('.qui').textContent));
    a.appendChild(bloc);
    if(i){var li=el('li','');li.appendChild(a);ol.appendChild(li)}else g.appendChild(a);
  });
  if(l.length>1)g.appendChild(ol);
}
function appliquer(){
  var n=0;R.forEach(function(r){var ok=passe(r);r.hidden=!ok;if(ok)n++});
  document.getElementById('compte').textContent=tr('compte',n+'|'+R.length);
  document.getElementById('aucune').hidden=n>0;
  [].forEach.call(document.querySelectorAll('[data-groupe]'),function(s){
    s.hidden=!s.querySelector('[data-offre]:not([hidden])')});
  proches();
}
function poser(l){
  L=connue(l);
  [].forEach.call(document.querySelectorAll('[data-t]'),function(x){x.textContent=tr(x.getAttribute('data-t'),x.getAttribute('data-sub'))});
  [].forEach.call(document.querySelectorAll('[data-m]'),function(x){
    x.textContent=new Date(2027,x.getAttribute('data-m')-1,15).toLocaleDateString(L,{month:'long'})});
  [].forEach.call(document.querySelectorAll('#langues button[data-lang]'),function(b){
    b.setAttribute('aria-pressed',String(b.getAttribute('data-lang')===L))});
  document.documentElement.lang=L;document.title=tr(D.page+'_titre')+' | Sailing More';
  appliquer();
}
[].forEach.call(document.querySelectorAll('.filtres select,.filtres input'),function(s){
  s.addEventListener('input',appliquer);s.addEventListener('change',appliquer)});
[].forEach.call(document.querySelectorAll('#langues button[data-lang]'),function(b){
  b.addEventListener('click',function(){var v=b.getAttribute('data-lang');
    if(window.smChoisirLangue)window.smChoisirLangue(v);poser(v)})});
var depart='fr';try{depart=window.smLangue?window.smLangue():'fr'}catch(x){}
poser(depart);
/* Position : la demande unique vit dans geo-accueil.js ; sans accord, le bloc reste caché. */
if(window.smGeo)window.smGeo.sur(function(g){POS=g;proches()});
"""


def gabarit(page: str, cle: str, seo_titre: str, seo_desc: str, corps: str, geo: bool = False) -> str:
    """La page complète : même barre, même feuille (comparatif des stages en D5) pour les deux pages."""
    import jsonld
    import site_blocks
    donnees = {"t": TX.T, "page": cle}
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{e(seo_titre)}</title>"
            f'<link rel="canonical" href="https://sailingmore.fr/{page}">'
            f"{jsonld.page_simple(page, TX.T['fr'][cle + '_titre'])}"
            f'<meta name="description" content="{e(seo_desc)}">'
            f"{jsonld.social(page, seo_titre, seo_desc)}"
            f"<style>{site_blocks.ENTETE_CSS}{CS.CSS}{CSS}</style></head><body>\n"
            f'{site_blocks.entete_site(page, site_blocks.LANGUES)}\n<main class="page">{corps}</main>'
            '<script id="donnees" type="application/json">'
            + json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/") + "</script>"
            + ('<script src="/geo-accueil.js"></script>' if geo else "")
            + "<script>" + JS + "</script></body></html>")


def carte(o: dict) -> str:
    pos = POSITIONS.get(o["ville"])
    coord = f' data-lat="{pos[0]}" data-lon="{pos[1]}"' if pos else ""
    mois = "" if o.get("mois") else " · " + t("m_nd")
    return (f'<article class="carte-tb" data-offre="{e(o["cle"])}" data-qui="{e(o["prestataire"])}" {attributs(o)}{coord}>'
            + titre_offre(o, "h3")
            + f'<p class="qui">{e(o["prestataire"])} · {lieu(o["ville"])}, {lieu(o["pays"])}</p>'
            + f"<p>{duree(o)} · {groupe(o)}</p><p>{prix(o)}</p>"
            + f'<p class="quand">{t("verifie", sub=(date_fr(o["verifie"]),))}{mois}</p>'
            + f'<p class="voir"><a href="{e(o["lien"])}" rel="nofollow noopener" target="_blank">{t("voir")}</a></p></article>')


def date_fr(iso: str) -> str:
    a, m, j = iso.split("-")
    return f"{j}/{m}/{a}"


def construire(d: dict | None = None) -> str:
    d = d if d is not None else charger()
    offres = d["offres"]
    nb_pays = len({o["pays"] for o in offres} - {"Plusieurs pays"})
    nb_prix = sum(1 for o in offres if o.get("prix_publie"))
    corps = (t("retour", "a", attrs=' class="retour" href="/"')
             + t("offre_titre", "h1")
             + t("offre_chapo", "p", sub=(len(offres), nb_pays, nb_prix), attrs=' class="chapo"')
             + '<section class="une" id="une" aria-labelledby="une-titre" hidden>'
             + t("proche", "h2", attrs=' id="une-titre"') + t("proche_note", "p", attrs=' class="une-note"')
             + '<div class="une-g" id="une-g"></div></section>'
             + filtres(offres)
             + f'<p class="compte" id="compte" role="status" aria-live="polite">{len(offres)} / {len(offres)}</p>'
             + '<div class="cartes">' + "".join(carte(o) for o in offres) + "</div>"
             + t("aucune", "p", attrs=' class="aucune" id="aucune" hidden')
             + '<p class="pied">' + t("vers_comparatif", "a", attrs=' href="comparatif-team-building.html"') + "</p>"
             + t("pied", "p", attrs=' class="pied"'))
    return gabarit(PAGE, "offre", "Team building voile en Europe : les offres | Sailing More",
                   f"{len(offres)} offres de team building à la voile dans {nb_pays} pays : recherche par pays, "
                   "taille du groupe, durée et mois. Lien vers chaque source.", corps, geo=True)


def ecrire_page(dossier: Path) -> int:
    dossier.mkdir(parents=True, exist_ok=True)
    d = charger()
    import tete_page  # noqa: PLC0415  (tâche 31 : la page lancée seule garde canonical et hreflang)
    (dossier / PAGE).write_text(tete_page.appliquer(construire(d), PAGE), encoding="utf-8")
    return len(d["offres"])


if __name__ == "__main__":
    print(ecrire_page(SP.ICI / "projets/sailingmore/site"), "offre(s) de team building")
