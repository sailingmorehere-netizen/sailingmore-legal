"""Questionnaire d'arrivée de `stages.html` (tâche 92, 02/12/2026) — une seule source.

Spec : projets/sailingmore/1-direction/questionnaire-stages-spec-20261126.md. Ce lot ne contient que
la partie qui ne dépend pas des comptes : le panneau, les trois questions, les filtres réels de la page,
le récapitulatif et la mémoire locale (`localStorage`, un an, clé `sm_questionnaire_stages`).
Hors lot : le bloc « créer un compte », le point rouge du menu, les compteurs de mesure.
Aucun appel serveur, aucun cookie, aucune réponse envoyée.

`stages_page.py` importe ce module et en tire : les textes (rangés dans `UI`, lus par `t(k)`), le CSS,
le HTML des trois filtres ajoutés et du panneau, et le JavaScript (inséré avant `remplir();`).
Les pages de langue (de, en, es, it, pt) sont dérivées de cette même page : elles reçoivent donc le
panneau, traduit par le mécanisme `UI[langue]` déjà utilisé par le reste de la page.
"""
from __future__ import annotations

CLE = "sm_questionnaire_stages"

TEXTES = {
    "fr": {
        "q_etape": "Étape {n} sur {m}", "q_recap_t": "Récapitulatif",
        "q_ou": "Où voulez-vous naviguer ?", "q_budget": "Quel budget ?", "q_genre": "Quel genre de stage ?",
        "q_dist": "À quelle distance de chez vous ?", "q_autre": "Autre pays", "q_autour": "Autour de moi",
        "q_pays_retour": "Choisir un pays plutôt", "q_peu": "Peu importe", "q_suivant": "Suivant",
        "q_toute_eu": "Toute l'Europe", "q_km": "{n} km",
        "q_b1": "Moins de 150 €", "q_b2": "150 à 300 €", "q_b3": "300 à 600 €", "q_b4": "600 € et plus",
        "q_g_apprentissage": "Apprendre", "q_g_theorie": "Théorie", "q_g_croisiere": "Croisière",
        "q_g_traversee": "Traversée",
        "q_n": "{n} offres", "q_n1": "1 offre", "q_res": "{n} stages correspondent", "q_res1": "1 stage correspond",
        "q_pos_attente": "Position demandée à votre navigateur…",
        "q_pos_non": "Position indisponible. Choisissez un pays.",
        "q_l_ou": "Où", "q_l_budget": "Budget", "q_l_genre": "Genre",
        "q_modifier": "modifier", "q_modifier_a": "Modifier : {x}", "q_voir": "Voir les stages",
        "q_direct": "Aller directement aux stages", "q_fermer": "Fermer",
        "q_rouvrir": "Modifier mes réglages", "q_dans": "à moins de {n} km",
        "q_f_prixmin": "Prix min.", "q_f_genre": "Genre de stage", "q_f_rayon": "Distance",
    },
    "en": {
        "q_etape": "Step {n} of {m}", "q_recap_t": "Summary",
        "q_ou": "Where do you want to sail?", "q_budget": "What budget?", "q_genre": "What kind of course?",
        "q_dist": "How far from home?", "q_autre": "Other country", "q_autour": "Around me",
        "q_pays_retour": "Pick a country instead", "q_peu": "Doesn't matter", "q_suivant": "Next",
        "q_toute_eu": "All of Europe", "q_km": "{n} km",
        "q_b1": "Under €150", "q_b2": "€150 to €300", "q_b3": "€300 to €600", "q_b4": "€600 and more",
        "q_g_apprentissage": "Learn to sail", "q_g_theorie": "Theory", "q_g_croisiere": "Cruise",
        "q_g_traversee": "Crossing",
        "q_n": "{n} offers", "q_n1": "1 offer", "q_res": "{n} courses match", "q_res1": "1 course matches",
        "q_pos_attente": "Asking your browser for your position…",
        "q_pos_non": "Position unavailable. Pick a country instead.",
        "q_l_ou": "Where", "q_l_budget": "Budget", "q_l_genre": "Kind",
        "q_modifier": "change", "q_modifier_a": "Change: {x}", "q_voir": "See the courses",
        "q_direct": "Go straight to the courses", "q_fermer": "Close",
        "q_rouvrir": "Change my settings", "q_dans": "within {n} km",
        "q_f_prixmin": "Min. price", "q_f_genre": "Kind of course", "q_f_rayon": "Distance",
    },
    "de": {
        "q_etape": "Schritt {n} von {m}", "q_recap_t": "Zusammenfassung",
        "q_ou": "Wo möchten Sie segeln?", "q_budget": "Welches Budget?", "q_genre": "Welche Art von Kurs?",
        "q_dist": "Wie weit von zu Hause?", "q_autre": "Anderes Land", "q_autour": "In meiner Nähe",
        "q_pays_retour": "Stattdessen ein Land wählen", "q_peu": "Egal", "q_suivant": "Weiter",
        "q_toute_eu": "Ganz Europa", "q_km": "{n} km",
        "q_b1": "Unter 150 €", "q_b2": "150 bis 300 €", "q_b3": "300 bis 600 €", "q_b4": "600 € und mehr",
        "q_g_apprentissage": "Segeln lernen", "q_g_theorie": "Theorie", "q_g_croisiere": "Törn",
        "q_g_traversee": "Überfahrt",
        "q_n": "{n} Angebote", "q_n1": "1 Angebot", "q_res": "{n} Kurse passen", "q_res1": "1 Kurs passt",
        "q_pos_attente": "Ihr Browser wird nach dem Standort gefragt …",
        "q_pos_non": "Standort nicht verfügbar. Wählen Sie ein Land.",
        "q_l_ou": "Wo", "q_l_budget": "Budget", "q_l_genre": "Art",
        "q_modifier": "ändern", "q_modifier_a": "Ändern: {x}", "q_voir": "Kurse ansehen",
        "q_direct": "Direkt zu den Kursen", "q_fermer": "Schließen",
        "q_rouvrir": "Meine Einstellungen ändern", "q_dans": "im Umkreis von {n} km",
        "q_f_prixmin": "Mindestpreis", "q_f_genre": "Kursart", "q_f_rayon": "Entfernung",
    },
    "it": {
        "q_etape": "Passo {n} di {m}", "q_recap_t": "Riepilogo",
        "q_ou": "Dove vuoi navigare?", "q_budget": "Che budget hai?", "q_genre": "Che tipo di corso?",
        "q_dist": "A che distanza da casa?", "q_autre": "Altro paese", "q_autour": "Vicino a me",
        "q_pays_retour": "Scegli invece un paese", "q_peu": "Non importa", "q_suivant": "Avanti",
        "q_toute_eu": "Tutta l'Europa", "q_km": "{n} km",
        "q_b1": "Meno di 150 €", "q_b2": "Da 150 a 300 €", "q_b3": "Da 300 a 600 €", "q_b4": "600 € e oltre",
        "q_g_apprentissage": "Imparare", "q_g_theorie": "Teoria", "q_g_croisiere": "Crociera",
        "q_g_traversee": "Traversata",
        "q_n": "{n} offerte", "q_n1": "1 offerta", "q_res": "{n} corsi corrispondono", "q_res1": "1 corso corrisponde",
        "q_pos_attente": "Chiedo la posizione al browser…",
        "q_pos_non": "Posizione non disponibile. Scegli un paese.",
        "q_l_ou": "Dove", "q_l_budget": "Budget", "q_l_genre": "Tipo",
        "q_modifier": "modifica", "q_modifier_a": "Modifica: {x}", "q_voir": "Vedi i corsi",
        "q_direct": "Vai direttamente ai corsi", "q_fermer": "Chiudi",
        "q_rouvrir": "Modifica le mie impostazioni", "q_dans": "entro {n} km",
        "q_f_prixmin": "Prezzo min.", "q_f_genre": "Tipo di corso", "q_f_rayon": "Distanza",
    },
    "es": {
        "q_etape": "Paso {n} de {m}", "q_recap_t": "Resumen",
        "q_ou": "¿Dónde quieres navegar?", "q_budget": "¿Qué presupuesto?", "q_genre": "¿Qué tipo de curso?",
        "q_dist": "¿A qué distancia de casa?", "q_autre": "Otro país", "q_autour": "Cerca de mí",
        "q_pays_retour": "Elegir un país", "q_peu": "Da igual", "q_suivant": "Siguiente",
        "q_toute_eu": "Toda Europa", "q_km": "{n} km",
        "q_b1": "Menos de 150 €", "q_b2": "De 150 a 300 €", "q_b3": "De 300 a 600 €", "q_b4": "600 € o más",
        "q_g_apprentissage": "Aprender", "q_g_theorie": "Teoría", "q_g_croisiere": "Crucero",
        "q_g_traversee": "Travesía",
        "q_n": "{n} ofertas", "q_n1": "1 oferta", "q_res": "{n} cursos coinciden", "q_res1": "1 curso coincide",
        "q_pos_attente": "Pidiendo la posición al navegador…",
        "q_pos_non": "Posición no disponible. Elige un país.",
        "q_l_ou": "Dónde", "q_l_budget": "Presupuesto", "q_l_genre": "Tipo",
        "q_modifier": "modificar", "q_modifier_a": "Modificar: {x}", "q_voir": "Ver los cursos",
        "q_direct": "Ir directamente a los cursos", "q_fermer": "Cerrar",
        "q_rouvrir": "Modificar mis ajustes", "q_dans": "a menos de {n} km",
        "q_f_prixmin": "Precio mín.", "q_f_genre": "Tipo de curso", "q_f_rayon": "Distancia",
    },
    "pt": {
        "q_etape": "Passo {n} de {m}", "q_recap_t": "Resumo",
        "q_ou": "Onde quer navegar?", "q_budget": "Que orçamento?", "q_genre": "Que tipo de curso?",
        "q_dist": "A que distância de casa?", "q_autre": "Outro país", "q_autour": "Perto de mim",
        "q_pays_retour": "Escolher um país", "q_peu": "Tanto faz", "q_suivant": "Seguinte",
        "q_toute_eu": "Toda a Europa", "q_km": "{n} km",
        "q_b1": "Menos de 150 €", "q_b2": "De 150 a 300 €", "q_b3": "De 300 a 600 €", "q_b4": "600 € ou mais",
        "q_g_apprentissage": "Aprender", "q_g_theorie": "Teoria", "q_g_croisiere": "Cruzeiro",
        "q_g_traversee": "Travessia",
        "q_n": "{n} ofertas", "q_n1": "1 oferta", "q_res": "{n} cursos correspondem", "q_res1": "1 curso corresponde",
        "q_pos_attente": "A pedir a posição ao navegador…",
        "q_pos_non": "Posição indisponível. Escolha um país.",
        "q_l_ou": "Onde", "q_l_budget": "Orçamento", "q_l_genre": "Tipo",
        "q_modifier": "alterar", "q_modifier_a": "Alterar: {x}", "q_voir": "Ver os cursos",
        "q_direct": "Ir diretamente aos cursos", "q_fermer": "Fechar",
        "q_rouvrir": "Alterar as minhas definições", "q_dans": "a menos de {n} km",
        "q_f_prixmin": "Preço mín.", "q_f_genre": "Tipo de curso", "q_f_rayon": "Distância",
    },
    "pl": {
        "q_etape": "Krok {n} z {m}", "q_recap_t": "Podsumowanie",
        "q_ou": "Gdzie chcesz żeglować?", "q_budget": "Jaki budżet?", "q_genre": "Jaki rodzaj kursu?",
        "q_dist": "Jak daleko od domu?", "q_autre": "Inny kraj", "q_autour": "Blisko mnie",
        "q_pays_retour": "Wybierz raczej kraj", "q_peu": "Bez znaczenia", "q_suivant": "Dalej",
        "q_toute_eu": "Cała Europa", "q_km": "{n} km",
        "q_b1": "Poniżej 150 €", "q_b2": "150–300 €", "q_b3": "300–600 €", "q_b4": "600 € i więcej",
        "q_g_apprentissage": "Nauka", "q_g_theorie": "Teoria", "q_g_croisiere": "Rejs",
        "q_g_traversee": "Przeprawa",
        "q_n": "Ofert: {n}", "q_n1": "1 oferta", "q_res": "Pasujących kursów: {n}", "q_res1": "Pasuje 1 kurs",
        "q_pos_attente": "Pytam przeglądarkę o położenie…",
        "q_pos_non": "Położenie niedostępne. Wybierz kraj.",
        "q_l_ou": "Gdzie", "q_l_budget": "Budżet", "q_l_genre": "Rodzaj",
        "q_modifier": "zmień", "q_modifier_a": "Zmień: {x}", "q_voir": "Zobacz kursy",
        "q_direct": "Przejdź od razu do kursów", "q_fermer": "Zamknij",
        "q_rouvrir": "Zmień moje ustawienia", "q_dans": "w promieniu {n} km",
        "q_f_prixmin": "Cena min.", "q_f_genre": "Rodzaj kursu", "q_f_rayon": "Odległość",
    },
}

# Trois filtres réels ajoutés à la grille de filtres de la page (rien de parallèle : ils passent par
# `dessiner()`, l'adresse `?prix_min=&genre=&rayon=` et le badge « filtres actifs » comme les autres).
FILTRES_HTML = (
    '<label><span data-q="q_f_prixmin">Prix min.</span><input id="f-prix-min" type="number" min="0" step="50" inputmode="numeric"></label>'
    '<label><span data-q="q_f_genre">Genre de stage</span><select id="f-genre"></select></label>'
    '<label><span data-q="q_f_rayon">Distance</span><select id="f-rayon"></select></label>'
    '<button type="button" class="qs-rouvrir" id="q-rouvrir" data-q="q_rouvrir">Modifier mes réglages</button>'
)
# Le panneau est vide dans le HTML (aucun poids) : le script le remplit, et seulement s'il s'ouvre.
PANNEAU_HTML = '<section class="qs" id="qs" role="dialog" aria-modal="false" aria-labelledby="qs-t" hidden></section>'

CSS = """
/* ── Questionnaire d'arrivée (tâche 92) : 70 % de la hauteur, ancré en bas, jamais bloquant :
   pas de voile, pas de flou, la page défile derrière. ── */
.qs{position:fixed;left:0;right:0;bottom:0;height:70vh;height:70dvh;max-width:44rem;margin:0 auto;z-index:900;
  box-sizing:border-box;display:flex;flex-direction:column;background:#fff;color:#0b1220;font-size:1rem;line-height:1.35;
  border:1px solid #dde2ee;border-bottom:0;border-radius:16px 16px 0 0;box-shadow:0 -6px 28px rgba(11,18,32,.26);
  padding:.7rem 1rem 1rem;overflow:hidden}
.qs[hidden]{display:none}
body.qs-ouvert{padding-bottom:70vh}
.qs-tete{display:flex;align-items:center;justify-content:space-between;gap:.6rem;flex:none}
.qs-et{margin:0;font-size:1rem;font-weight:700;color:#475067}
.qs-x{flex:none;width:48px;height:48px;margin:-.2rem -.5rem 0 0;border:0;border-radius:50%;background:transparent;
  color:#0b1220;font:inherit;font-size:1.25rem;cursor:pointer}
.qs-x:hover{background:#f0f3ff}
.qs-c{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;padding:.2rem .1rem}
.qs h2{margin:.2rem 0 .8rem;font-size:1.3rem;line-height:1.25;font-weight:800;color:#0b1220;text-transform:none;letter-spacing:0}
.qs h2:focus{outline:none}
.qs-b{display:flex;align-items:center;justify-content:space-between;gap:.6rem;box-sizing:border-box;width:100%;
  min-height:48px;margin:0 0 .5rem;padding:.55rem .9rem;border:2px solid #8a93ab;border-radius:10px;background:#fff;
  color:#0b1220;font:inherit;font-size:1rem;text-align:left;cursor:pointer}
.qs-b:hover{background:#f0f3ff}
.qs-b[aria-pressed="true"],.qs-b[aria-expanded="true"]{border-color:#1c46ff}
.qs-b[aria-pressed="true"]{background:#1c46ff;color:#fff}
.qs-n{flex:none;font-size:1rem;font-variant-numeric:tabular-nums;opacity:.85}
.qs-p{justify-content:center;background:#1c46ff;border-color:#1c46ff;color:#fff;font-weight:700}
.qs-p:hover{background:#1637cc}
.qs-l2{border-style:dashed}
.qs-sous{display:block;margin:0 0 .5rem}
.qs-msg{margin:.2rem 0 .6rem;font-size:1rem;color:#475067}
.qs-r{margin:.4rem 0 0;font-size:1rem;font-weight:700;color:#0b1220}
.qs-rec{list-style:none;margin:0 0 .8rem;padding:0}
.qs-rec li{display:flex;align-items:center;justify-content:space-between;gap:.6rem;min-height:48px;border-bottom:1px solid #dde2ee}
.qs-rec .qs-m{flex:none;min-height:48px;min-width:48px;padding:0 .4rem;border:0;background:transparent;color:#1c46ff;
  font:inherit;font-size:1rem;text-decoration:underline;cursor:pointer}
.qs-d{display:flex;align-items:center;justify-content:center;flex:none;min-height:48px;margin-top:.3rem;color:#1c46ff;
  font-size:1rem;text-decoration:underline}
.qs button:focus-visible,.qs a:focus-visible,.qs-rouvrir:focus-visible{outline:3px solid #0b1220;outline-offset:2px}
.qs-rouvrir{align-self:end;min-height:48px;padding:.5rem .8rem;border:0;background:transparent;color:#1c46ff;font:inherit;
  font-size:1rem;text-decoration:underline;cursor:pointer;text-align:left}
@media (prefers-reduced-motion:no-preference){.qs{animation:qs-monte .22s ease-out}}
@keyframes qs-monte{from{transform:translateY(24px);opacity:.4}to{transform:none;opacity:1}}
"""

JS = r"""
/* ── Questionnaire d'arrivée (tâche 92, 02/12/2026). Chaque réponse pose la valeur d'un filtre RÉEL de la
   page (f-pays, f-rayon, f-prix-min + f-prix, f-genre) puis appelle dessiner() : aucun filtre parallèle.
   Tout est local : localStorage `sm_questionnaire_stages` (un an). Aucun appel serveur, aucun cookie.
   Les textes viennent de t() ; les compteurs sont calculés sur D.offres (les données de la page). ── */
var QK='__CLE__',QB=[['b1',0,150],['b2',150,300],['b3',300,600],['b4',600,null]],
    QG=['apprentissage','theorie','croisiere','traversee'],QR=[50,200,800];
var QS={mode:'pays',pays:'',rayon:'',budget:'',genre:''},QFAIT=false,QN=0,QRET=false,QFOC=null,QAUTRE=false,QMSG='',QPRE='';
function qEl(i){return document.getElementById(i)}
function qTxt(k,o){var s=t(k);for(var x in (o||{}))s=s.replace('{'+x+'}',o[x]);return s}
function qNb(n){return n===1?t('q_n1'):qTxt('q_n',{n:n})}
function qCompte(f){var n=0;D.offres.forEach(function(o){if(f(o))n++});return n}
function qBande(b){return qCompte(function(o){var p=o.prix_eur;return p!=null&&p>=b[1]&&(b[2]==null||p<=b[2])})}
function qRayonN(r){return r==='eu'?D.offres.length:qCompte(function(o){var d=distance(o);return d!=null&&d<=+r})}
function qPaysListe(){
  var c={},nom={};D.offres.forEach(function(o){if(o.pays){c[o.pays]=(c[o.pays]||0)+1;nom[o.pays]=o.pays_nom||o.pays}});
  var l=Object.keys(c).sort(function(a,b){return c[b]-c[a]||(nom[a]>nom[b]?1:-1)});
  return {c:c,nom:nom,l:l};
}
function qNomPays(code,nomFr){
  for(var k in ISO2ISO3){if(ISO2ISO3[k]===code){try{var n=new Intl.DisplayNames([L],{type:'region'}).of(k);if(n)return n}catch(e){}break}}
  return nomFr;
}
function qDrapeau(code){
  for(var k in ISO2ISO3){if(ISO2ISO3[k]===code&&k.length===2){
    return String.fromCodePoint(0x1F1E6+k.charCodeAt(0)-65,0x1F1E6+k.charCodeAt(1)-65)+' '}}
  return '';
}
function qBouton(a,v,etiquette,n,presse){
  return '<button type="button" class="qs-b" data-a="'+a+'" data-v="'+esc(v)+'" aria-pressed="'+(presse?'true':'false')+'">'
    +'<span class="qs-l">'+esc(etiquette)+'</span>'+(n==null?'':'<span class="qs-n">'+esc(qNb(n))+'</span>')+'</button>';
}
function qPeu(a,presse){return qBouton(a,'',t('q_peu'),null,presse)}
function qLibelle(i){
  var P=qPaysListe();
  if(i===0){
    if(QS.mode==='autour'&&QS.rayon)return QS.rayon==='eu'?t('q_toute_eu'):qTxt('q_dans',{n:QS.rayon});
    return QS.pays?qNomPays(QS.pays,P.nom[QS.pays]||QS.pays):t('q_peu');
  }
  if(i===1){var b=QB.filter(function(x){return x[0]===QS.budget})[0];return b?t('q_'+b[0]):t('q_peu')}
  return QS.genre?t('q_g_'+QS.genre):t('q_peu');
}
function qCorps(){
  var h='',P=qPaysListe(),i;
  if(QN===0){
    if(QS.mode==='autour'){
      h+='<h2 id="qs-t" tabindex="-1">'+esc(t('q_dist'))+'</h2>';
      QR.forEach(function(r){h+=qBouton('rayon',String(r),qTxt('q_km',{n:r}),qRayonN(r),QS.rayon===String(r))});
      h+=qBouton('rayon','eu',t('q_toute_eu'),qRayonN('eu'),QS.rayon==='eu');
      h+='<button type="button" class="qs-b qs-l2" data-a="paysmode">'+esc(t('q_pays_retour'))+'</button>';
    }else{
      var cur=QS.pays||QPRE,tete=[];
      if(QPRE&&P.c[QPRE])tete.push(QPRE);
      P.l.forEach(function(c){if(tete.length<5&&tete.indexOf(c)<0)tete.push(c)});
      h+='<h2 id="qs-t" tabindex="-1">'+esc(t('q_ou'))+'</h2>';
      tete.forEach(function(c){h+=qBouton('pays',c,qDrapeau(c)+qNomPays(c,P.nom[c]),P.c[c],cur===c)});
      var reste=P.l.filter(function(c){return tete.indexOf(c)<0});
      if(reste.length){
        h+='<button type="button" class="qs-b" data-a="autre" aria-expanded="'+(QAUTRE?'true':'false')+'"><span class="qs-l">'+esc(t('q_autre'))+'</span><span aria-hidden="true">'+(QAUTRE?'▲':'▼')+'</span></button>';
        if(QAUTRE)reste.forEach(function(c){h+=qBouton('pays',c,qDrapeau(c)+qNomPays(c,P.nom[c]),P.c[c],cur===c)});
      }
      h+='<button type="button" class="qs-b qs-l2" data-a="autour">'+esc(t('q_autour'))+'</button>';
      h+=qBouton('pays','',t('q_peu'),null,!cur&&QFAIT);
      h+='<button type="button" class="qs-b qs-p" data-a="suivant">'+esc(t('q_suivant'))+'</button>';
    }
    if(QMSG)h+='<p class="qs-msg" role="status">'+esc(QMSG)+'</p>';
  }else if(QN===1){
    h+='<h2 id="qs-t" tabindex="-1">'+esc(t('q_budget'))+'</h2>';
    QB.forEach(function(b){h+=qBouton('budget',b[0],t('q_'+b[0]),qBande(b),QS.budget===b[0])});
    h+=qPeu('budget',!QS.budget&&QFAIT);
  }else if(QN===2){
    h+='<h2 id="qs-t" tabindex="-1">'+esc(t('q_genre'))+'</h2>';
    QG.forEach(function(g){var n=qCompte(function(o){return o.type===g});if(n)h+=qBouton('genre',g,t('q_g_'+g),n,QS.genre===g)});
    h+=qPeu('genre',!QS.genre&&QFAIT);
  }else{
    h+='<h2 id="qs-t" tabindex="-1">'+esc(t('q_recap_t'))+'</h2><ul class="qs-rec">';
    [['q_l_ou',0],['q_l_budget',1],['q_l_genre',2]].forEach(function(x){
      h+='<li><span><b>'+esc(t(x[0]))+'</b> : '+esc(qLibelle(x[1]))+'</span><button type="button" class="qs-m" data-a="modif" data-v="'+x[1]
        +'" aria-label="'+esc(qTxt('q_modifier_a',{x:t(x[0])}))+'">'+esc(t('q_modifier'))+'</button></li>'});
    h+='</ul><button type="button" class="qs-b qs-p" data-a="fin">'+esc(t('q_voir'))+'</button>';
  }
  return h;
}
function qRendre(garder){
  var P=qEl('qs');if(!P||P.hidden)return;
  var n=VUS.length,res=n===1?t('q_res1'):qTxt('q_res',{n:n});
  P.innerHTML='<div class="qs-tete"><p class="qs-et">'+esc(QN<3?qTxt('q_etape',{n:QN+1,m:3}):t('q_recap_t'))
    +'</p><button type="button" class="qs-x" data-a="fermer" aria-label="'+esc(t('q_fermer'))+'">✕</button></div>'
    +'<div class="qs-c">'+qCorps()+'<p class="qs-r" id="qs-res" role="status" aria-live="polite">'+esc(res)+'</p></div>'
    +'<a class="qs-d" href="#liste" data-a="direct">'+esc(t('q_direct'))+'</a>';
  var f=garder?P.querySelector(garder):null;
  if(!f)f=qEl('qs-t');
  if(f)try{f.focus({preventScroll:true})}catch(e){}
}
function qSet(id,v){var e=qEl(id);if(e)e.value=v}
function qLire(){
  try{var o=JSON.parse(localStorage.getItem(QK)||'null');
    if(o&&o.v===1&&o.exp>Date.now()&&o.rep&&typeof o.rep==='object')return o.rep}catch(e){}
  return null;
}
function qEcrire(){
  try{localStorage.setItem(QK,JSON.stringify({v:1,exp:Date.now()+365*864e5,rep:QS}))}catch(e){}
}
/* Pose les réponses sur les filtres réels. */
function qAppliquer(sansDessin){
  var b=QB.filter(function(x){return x[0]===QS.budget})[0];
  qSet('f-pays',QS.mode==='pays'?QS.pays:'');
  qSet('f-rayon',QS.mode==='autour'&&QS.rayon&&QS.rayon!=='eu'?QS.rayon:'');
  qSet('f-prix-min',b?String(b[1]):'');
  qSet('f-prix',b&&b[2]!=null?String(b[2]):'');
  qSet('f-genre',QS.genre);
  majBadge();
  if(!sansDessin)dessiner();
}
function qSuite(){
  qAppliquer();
  if(QRET||QN>=2){QN=3;QRET=false;QFAIT=true;qEcrire()}else{QN++;if(QFAIT)qEcrire()}
  qRendre();
}
function qPosition(silencieux){
  if(!navigator.geolocation){if(!silencieux){QMSG=t('q_pos_non');qRendre('[data-a="autour"]')}return}
  if(!silencieux){QMSG=t('q_pos_attente');qRendre('[data-a="autour"]')}
  navigator.geolocation.getCurrentPosition(function(p){
    POS=[p.coords.latitude,p.coords.longitude,'gps'];QMSG='';
    if(!silencieux){QS.mode='autour';QS.pays='';QS.rayon=''}
    qAppliquer();qRendre();
  },function(){if(!silencieux){QMSG=t('q_pos_non');qRendre('[data-a="autour"]')}},{timeout:15000,maximumAge:600000});
}
function qOuvrir(n){
  QN=n||0;QRET=false;QAUTRE=false;QMSG='';
  QFOC=document.activeElement;
  var P=qEl('qs');P.hidden=false;document.body.classList.add('qs-ouvert');qRendre();
}
function qFermer(){
  var P=qEl('qs');if(P.hidden)return;
  P.hidden=true;P.innerHTML='';document.body.classList.remove('qs-ouvert');
  var f=QFOC;
  if(!f||f===document.body||!document.body.contains(f)){f=qEl('q-rouvrir');
    if(!f||!f.offsetParent){f=document.querySelector('h1');if(f)f.setAttribute('tabindex','-1')}}
  if(f)try{f.focus({preventScroll:true})}catch(e){}
}
function qClic(ev){
  var b=ev.target.closest?ev.target.closest('[data-a]'):null;if(!b)return;
  var a=b.getAttribute('data-a'),v=b.getAttribute('data-v')||'';
  if(a==='fermer'||a==='direct'){qFermer();return}
  ev.preventDefault();
  if(a==='pays'){QS.mode='pays';QS.pays=v;QS.rayon='';qSuite()}
  else if(a==='suivant'){QS.mode='pays';QS.pays=QS.pays||(QFAIT?'':QPRE);QS.rayon='';qSuite()}
  else if(a==='autre'){QAUTRE=!QAUTRE;qRendre('[data-a="autre"]')}
  else if(a==='autour'){qPosition(false)}
  else if(a==='paysmode'){QS.mode='pays';QS.rayon='';qAppliquer();qRendre()}
  else if(a==='rayon'){QS.rayon=v;QS.pays='';qSuite()}
  else if(a==='budget'){QS.budget=v;qSuite()}
  else if(a==='genre'){QS.genre=v;qSuite()}
  else if(a==='modif'){QN=+v;QRET=true;qRendre()}
  else if(a==='fin'){qFermer()}
}
/* Textes et listes des filtres ajoutés : rappelé par remplir() à chaque changement de langue. */
function qsLangue(){
  Array.prototype.forEach.call(document.querySelectorAll('[data-q]'),function(e){e.textContent=t(e.getAttribute('data-q'))});
  var g=qEl('f-genre');
  if(g){var vg=g.value;g.innerHTML='<option value="">'+esc(t('tous'))+'</option>'+QG.filter(function(x){return D.offres.some(function(o){return o.type===x})})
    .map(function(x){return '<option value="'+x+'">'+esc(t('q_g_'+x))+'</option>'}).join('');g.value=vg}
  var r=qEl('f-rayon');
  if(r){var vr=r.value;r.innerHTML='<option value="">'+esc(t('tous'))+'</option>'+QR.map(function(x){return '<option value="'+x+'">'+esc(qTxt('q_km',{n:x}))+'</option>'}).join('');r.value=vr}
  if(QFAIT)qAppliquer(true);  /* remplir() vide f-pays : on repose les réponses, l'appelant redessine */
  if(qEl('qs')&&!qEl('qs').hidden)qRendre();
}
function qInit(){
  var P=qEl('qs');if(!P)return;
  P.addEventListener('click',qClic);
  document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&!P.hidden){ev.preventDefault();qFermer()}});
  var r=qEl('q-rouvrir');if(r)r.addEventListener('click',function(){qOuvrir(0)});
  var s=qLire();
  if(s){
    QS=s;QFAIT=true;
    if(!/[?&](pays|prix|prix_min|genre|rayon)=/.test(location.search))qAppliquer();
    if(QS.mode==='autour'&&QS.rayon&&navigator.permissions&&navigator.permissions.query){
      navigator.permissions.query({name:'geolocation'}).then(function(p){if(p.state==='granted')qPosition(true)}).catch(function(){});
    }
    return;
  }
  qOuvrir(0);
  if(window.smPays&&window.smPays.pays)window.smPays.pays(function(p){
    if(!p||QFAIT||QS.pays)return;
    QPRE=p;
    if(!P.hidden&&QN===0&&QS.mode==='pays'){
      var ae=document.activeElement,sel=null;   /* le focus reste où il était, même après le redessin */
      if(ae&&P.contains(ae)&&ae.getAttribute('data-a'))
        sel='[data-a="'+ae.getAttribute('data-a')+'"]'+(ae.getAttribute('data-v')?'[data-v="'+ae.getAttribute('data-v')+'"]':'');
      qRendre(sel);
    }
  });
}
""".replace("__CLE__", CLE)
