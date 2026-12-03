#!/usr/bin/env python3
"""Génère site/comparatif-bateaux.html (comparatif + guide d'achat) et site/questionnaire-bateau.html
depuis scripts/bateaux_cotes.json + bateaux.json. Une seule source : bateaux_cotes.json.

Deux prix par bateau : neuf et occasion, chacun avec sa source et la date du relevé ; sinon
« non relevé » et la raison (prix_note). Jamais d'estimation.
"""
from __future__ import annotations
import json
import re
from html import escape as e
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = RACINE / "projets" / "sailingmore" / "site"
cotes = json.loads((RACINE / "scripts" / "bateaux_cotes.json").read_text(encoding="utf-8"))["bateaux"]
noms = json.loads((SITE / "bateaux.json").read_text(encoding="utf-8"))["bateaux"]
ordre = sorted(cotes, key=lambda s: noms.get(s, s).casefold())


def m(v):
    return "—" if v is None else f"{v:g} m".replace(".", ",")


def un_prix(b, genre):
    v = b.get(f"prix_{genre}_eur")
    if v is None:
        return '<span class="d">non relevé</span>'
    return (f'{v:,} €'.replace(",", " ") +
            f' <span class="d">({source(b.get(f"prix_{genre}_source") or "")} ; relevé le {e(b["prix_date"])})</span>')


def source(texte):
    """« libellé, https://… » devient un libellé cliquable."""
    libelle, sep, url = texte.rpartition(", https://")
    return f'<a href="https://{e(url)}" rel="nofollow">{e(libelle)}</a>' if sep else e(texte)


def remplace(page, motif, neuf):
    """Remplace le seul bloc de données d'une page déjà habillée ; échoue s'il a disparu."""
    page, n = re.subn(motif, lambda _: neuf, page, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"bloc introuvable : {motif}")
    return page


def fiche(slug):
    return f'bateaux/{slug}.html' if (SITE / "bateaux" / f"{slug}.html").exists() else None


lignes = []
for slug in ordre:
    b = cotes[slug]
    nom = e(noms.get(slug, slug))
    lien = fiche(slug)
    nom = f'<a href="{lien}">{nom}</a>' if lien else nom
    lignes.append(f'<tr><th scope="row">{nom}</th><td>{m(b.get("loa_m"))}</td><td>{m(b.get("mat_m"))}</td>'
                  f'<td>{m(b.get("tirant_m"))}</td><td>{un_prix(b, "neuf")}</td><td>{un_prix(b, "occasion")}</td>'
                  f'<td>{e(b["profil"]["public"])}</td></tr>')
notes = "".join(f'<li><strong>{e(noms.get(s, s))}</strong> : {e(cotes[s].get("prix_note", ""))}</li>'
                for s in ordre if cotes[s].get("prix_neuf_eur") is None or cotes[s].get("prix_occasion_eur") is None)

STYLE = ('<style>body{font:16px/1.5 system-ui,sans-serif;margin:0;color:#14213d}main{max-width:62rem;margin:0 auto;padding:1rem}'
         'table{border-collapse:collapse;width:100%}th,td{border:1px solid #cfd8e3;padding:.4rem .5rem;text-align:left;vertical-align:top}'
         '.d{color:#5b6b7f;font-size:.85em}.t{overflow-x:auto}button{font:inherit;padding:.6rem 1rem;margin:.25rem .25rem .25rem 0;'
         'border:1px solid #14213d;border-radius:.4rem;background:#fff;cursor:pointer}button:hover{background:#eef3f9}</style>')

GUIDE = """<h2 id="guide">Guide d'achat : neuf ou occasion</h2>
<h3>Neuf</h3>
<ul><li>Le prix catalogue ne comprend presque jamais voiles de rechange, chariot de mise à l'eau, bâche, housse ni gréement complet : demander la liste exacte de ce qui est fourni.</li>
<li>Pour un bateau de classe (Laser, 49er, iQFOiL, Hobie 16), vérifier auprès de la classe que le modèle est bien jaugé et accepté en régate.</li>
<li>Délai de livraison et garantie coque / mât / foils : les demander par écrit.</li></ul>
<h3>Occasion : ce qu'on vérifie avant d'acheter</h3>
<ul><li>Coque : osmose, fissures de gelcoat, zones détendues au pied de mât et autour des cadènes ; sur un bateau à dérive ou à foil, jeu du puits et état du bord d'attaque.</li>
<li>Gréement : âge du mât et des haubans, sertissages, poulies, drisses. Un gréement de plus de dix ans se change souvent d'un bloc.</li>
<li>Voiles : état du tissu (mou, jauni, couture fatiguée) ; une régate sérieuse demande souvent un jeu récent.</li>
<li>Papiers : facture ou acte de vente, numéro de coque, francisation si le bateau en relève, absence d'hypothèque maritime.</li>
<li>Remorque, moteur hors-bord, safrans, dérives : chaque pièce a son propre état, à regarder séparément.</li>
<li>Essai en navigation : rien ne remplace une sortie, ni un avis d'un régatier de la même série.</li></ul>
<h3>La première année</h3>
<p>Au prix d'achat s'ajoutent : assurance, place au port ou au club (ou remorque et stockage), hivernage et mise à l'eau, révision du gréement, voiles et petit matériel, licence fédérale et inscription aux régates. Demander un devis réel pour chaque poste avant de signer : aucun chiffre standard n'est donné ici faute de relevé sourcé.</p>
<h3>Ce qui se revend bien</h3>
<p>Les séries de classe actives, avec une flotte locale et un marché d'occasion suivi, se revendent plus facilement que les bateaux isolés. Un bateau entretenu, avec factures et voiles datées, se vend plus vite.</p>"""

INTRO = ("<p>Cotes relevées sur les sources citées dans chaque fiche. Un prix n'est affiché que s'il a une source et une date ; "
         "la source dit s'il s'agit d'un prix catalogue ou d'une médiane, et sur quoi elle porte. Jamais de fourchette ni "
         "d'estimation. Sinon la case dit « non relevé » et la raison suit sous le tableau.</p>")

html = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Comparatif des bateaux du cours : cotes, prix neuf et occasion | Sailing More</title>
<meta name="description" content="Comparatif des bateaux du cours de voile : longueur, hauteur de mât, tirant d'eau, prix neuf et prix d'occasion quand ils sont sourcés, et guide d'achat neuf et occasion.">
<link rel="canonical" href="https://sailingmore.fr/comparatif-bateaux.html">
{STYLE}</head><body><main>
<p><a href="bateaux/">← Fiches bateaux</a> · <a href="questionnaire-bateau.html">Questionnaire : trouver son bateau</a></p>
<h1>Comparatif des bateaux du cours</h1>
{INTRO}
<div class="t"><table>
<thead><tr><th scope="col">Bateau</th><th scope="col">Longueur</th><th scope="col">Mât</th><th scope="col">Tirant</th><th scope="col">Prix neuf</th><th scope="col">Prix d'occasion</th><th scope="col">À qui il s'adresse</th></tr></thead>
<tbody>
{chr(10).join(lignes)}
</tbody></table></div>
<h2>Pourquoi certains prix manquent</h2>
<ul>{notes}</ul>
<p>Pas sûr de ton choix ? <a href="questionnaire-bateau.html">Réponds au questionnaire</a> : il propose deux ou trois bateaux de cette liste.</p>
{GUIDE}
</main></body></html>
"""
cible = SITE / "comparatif-bateaux.html"
if cible.exists():  # page déjà habillée (peau, socle SEO) : seules les données changent
    html = cible.read_text(encoding="utf-8")
    html = remplace(html, r"<p>Cotes relevées sur les sources.*?</p>", INTRO)
    html = remplace(html, r"<tbody>.*?</tbody>", f"<tbody>\n{chr(10).join(lignes)}\n</tbody>")
    html = remplace(html, r"<h2[^>]*>Pourquoi certains prix manquent</h2>\s*<ul>.*?</ul>",
                    f"<h2>Pourquoi certains prix manquent</h2>\n<ul>{notes}</ul>")
cible.write_text(html, encoding="utf-8")

# --- questionnaire : une question par écran, données prises dans bateaux_cotes.json ---
data = {s: {"nom": noms.get(s, s), "fiche": fiche(s), "profil": cotes[s]["profil"],
            "neuf": cotes[s].get("prix_neuf_eur"), "occasion": cotes[s].get("prix_occasion_eur")} for s in ordre}
q = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Questionnaire : quel bateau choisir ? | Sailing More</title>
<meta name="description" content="Sept questions, une par écran, pour trouver un type de bateau parmi ceux du cours, avec leurs prix neuf et d'occasion quand ils sont sourcés.">
<link rel="canonical" href="https://sailingmore.fr/questionnaire-bateau.html">
{STYLE}</head><body><main>
<p><a href="comparatif-bateaux.html">← Comparatif et guide d'achat</a></p>
<h1>Quel bateau pour toi ?</h1>
<div id="ecran" aria-live="polite"><noscript>Ce questionnaire demande JavaScript ; le <a href="comparatif-bateaux.html">comparatif</a> donne la même liste.</noscript></div>
<script>
var B = {json.dumps(data, ensure_ascii=False)};
var Q = [
 ["milieu","Où navigues-tu ?",[["lac","Lac ou plan d'eau abrité"],["cotier","Mer côtière"],["large","Large, course au large"]]],
 ["equipage","Seul ou en équipage ?",[["solo","Seul"],["equipage","En équipage"]]],
 ["usage","Régate ou balade ?",[["regate","Régate"],["balade","Balade"]]],
 ["ticket","Budget d'achat",[["leger","Petit budget : planche, aile, dériveur léger"],["moyen","Budget moyen"],["lourd","Gros budget"],["projet","Projet de course professionnel"]]],
 ["entretien","Budget d'entretien par an",[["faible","Faible"],["moyen","Moyen"],["eleve","Élevé"],["tres_eleve","Très élevé"]]],
 ["hivernage","Peux-tu hiverner le bateau (hangar, port, place à terre) ?",[["oui","Oui"],["non","Non"]]],
 ["niveau","Ton niveau",[["0","Débutant"],["1","Je navigue déjà"],["2","Confirmé"],["3","Expert"]]]
];
var R = {{}}, i = 0, E = document.getElementById("ecran");
var RANG = {{leger:0,moyen:1,lourd:2,projet:3}}, ENT = {{faible:0,moyen:1,eleve:2,tres_eleve:3}};
function esc(t){{var d=document.createElement("div");d.textContent=t;return d.innerHTML}}
function prix(v){{return v===null?"non relevé":v.toLocaleString("fr-FR")+" €"}}
function ecran(){{
  if(i>=Q.length) return fin();
  var q=Q[i], h='<p class="d">Question '+(i+1)+' sur '+Q.length+'</p><h2>'+esc(q[1])+'</h2>';
  q[2].forEach(function(o){{h+='<button type="button" data-v="'+o[0]+'">'+esc(o[1])+'</button>'}});
  if(i>0) h+='<p><button type="button" data-retour="1">← Retour</button></p>';
  E.innerHTML=h;
  E.querySelectorAll("button[data-v]").forEach(function(b){{b.onclick=function(){{R[q[0]]=b.dataset.v;i++;ecran()}}}});
  var r=E.querySelector("[data-retour]"); if(r) r.onclick=function(){{i--;ecran()}};
}}
function fin(){{
  var L=Object.keys(B).map(function(s){{var p=B[s].profil,sc=0,x=null;
    if(R.hivernage==="non"&&p.hivernage==="requis") return null;
    if(p.milieu.indexOf(R.milieu)<0) return null;
    if(p.equipage!==R.equipage) sc+=2;
    if(p.usage.indexOf(R.usage)<0) sc+=2;
    sc+=Math.abs(RANG[p.ticket]-RANG[R.ticket])*2+Math.abs(ENT[p.entretien]-ENT[R.entretien]);
    sc+=Math.abs(p.niveau-Number(R.niveau))*2;
    return [sc,s]}}).filter(Boolean).sort(function(a,b){{return a[0]-b[0]}}).slice(0,3);
  var h='<h2>Ce qui te correspond le mieux</h2>';
  if(!L.length) h+='<p>Aucun bateau de la liste ne correspond à ces réponses (par exemple, un bateau à hiverner sans place d\\'hivernage). Reprends le questionnaire ou regarde le <a href="comparatif-bateaux.html">comparatif</a>.</p>';
  L.forEach(function(a){{var b=B[a[1]];
    h+='<div><h3>'+(b.fiche?'<a href="'+b.fiche+'">'+esc(b.nom)+'</a>':esc(b.nom))+'</h3><p>Prix neuf : '+prix(b.neuf)+' · Prix d\\'occasion : '+prix(b.occasion)+'</p></div>'}});
  h+='<p class="d">« Non relevé » : pas de prix sourcé à ce jour, voir les raisons dans le <a href="comparatif-bateaux.html">comparatif</a>.</p>';
  h+='<p><a href="comparatif-bateaux.html#guide">Guide d\\'achat neuf et occasion</a> · <button type="button" id="r">Recommencer</button></p>';
  E.innerHTML=h; document.getElementById("r").onclick=function(){{R={{}};i=0;ecran()}};
}}
ecran();
</script>
</main></body></html>
"""
cible = SITE / "questionnaire-bateau.html"
if cible.exists():
    q = remplace(cible.read_text(encoding="utf-8"), r"var B = \{.*?\};\n", f"var B = {json.dumps(data, ensure_ascii=False)};\n")
cible.write_text(q, encoding="utf-8")
print(f"{len(lignes)} lignes écrites ; questionnaire écrit")
