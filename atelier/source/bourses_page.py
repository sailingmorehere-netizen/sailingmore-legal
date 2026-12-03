#!/usr/bin/env python3
"""La page « bourse aux équipiers » : les groupes Facebook un par un, et leur carte.

Nicolas, 26/11/2026 : « on va faire une page bourse aux équipiers pour afficher la carte qu'on avait
créée pour l'accueil et on présente les différents groupes facebook ».

Design D5 (tâche 82) : parti « le tableau ». La page est écrite entière par `tete_page.document()` ;
la peau vient du socle, ici seulement la mise en page.

Une seule source pour la carte : `site_blocks.marques_bourses()` et `site_blocks.encart_france()`.
Les groupes sont lus dans `projets/sailingmore/bourses.json`, jamais recopiés ici.

Un seul écrivain : ce module. `accueil_site.py` l'appelle comme les autres pages et publie le fichier.
"""
from __future__ import annotations

import html as H
from pathlib import Path

import clics_sortants
import site_blocks
import tete_page

PAGE = "bourse-equipiers.html"

UI = {
    "fr": {
        "titre": "La bourse aux équipiers",
        "retour": "← Le site",
        "chapo": ("Ton prochain équipier est déjà là-dedans, en train de chercher un bateau. {n} groupes "
                  "Facebook où les équipages se font — tu entres, tu te présentes, tu embarques. On ne "
                  "prend rien, on ne modère rien, on ne s'interpose pas."),
        "annonce": ("On développe une application nouvelle génération pour la bourse aux équipiers — "
                    "en attendant, ces groupes restent le meilleur endroit pour embarquer."),
        "carte": "Où sont les groupes",
        "liste": "Les groupes, un par un",
        "groupe": "Groupe",
        "groupes": "groupes Facebook",
        "membres": "Membres",
        "total_membres": "membres en tout",
        "voir": "Ouvrir le groupe",
        "jeu": "jeu en ligne",
        "note": "Un groupe manque ?",
        "note_lien": "Écris-nous",
        "note_fin": " et il rejoint la carte.",
        "vide": "Aucun groupe affiché pour le moment.",
        "z_monde": "Monde entier",
        "bulle_participants": "participants",
        "alt": "Carte du monde des bourses aux équipiers : un bateau par groupe",
    },
    "en": {
        "titre": "Crew finder groups",
        "retour": "← The site",
        "chapo": ("Your next crew member is already in there, looking for a boat. {n} Facebook groups "
                  "where crews come together — you join, you introduce yourself, you sail. We take "
                  "nothing, moderate nothing, and step into nothing."),
        "annonce": ("We're building a next-generation app for crew finder — until it's out, these "
                    "groups are still the best place to get aboard."),
        "carte": "Where the groups are",
        "liste": "The groups, one by one",
        "groupe": "Group",
        "groupes": "Facebook groups",
        "membres": "Members",
        "total_membres": "members in all",
        "voir": "Open the group",
        "jeu": "online game",
        "note": "A group missing?",
        "note_lien": "Write to us",
        "note_fin": " and it goes on the map.",
        "vide": "No group listed at the moment.",
        "z_monde": "Worldwide",
        "bulle_participants": "participants",
        "alt": "World map of crew finder groups: one boat per group",
    },
    "de": {
        "titre": "Die Crewbörse",
        "retour": "← Zur Website",
        "chapo": ("Dein nächstes Crewmitglied ist schon da drin und sucht ein Boot. {n} Facebook-Gruppen, "
                  "in denen sich Crews finden — du trittst bei, stellst dich vor und gehst an Bord. Wir "
                  "nehmen nichts, moderieren nichts und mischen uns nicht ein."),
        "annonce": ("Wir entwickeln eine App der neuen Generation für die Crewbörse — bis dahin bleiben "
                    "diese Gruppen der beste Ort, um an Bord zu kommen."),
        "carte": "Wo die Gruppen sind",
        "liste": "Die Gruppen, eine nach der anderen",
        "groupe": "Gruppe",
        "groupes": "Facebook-Gruppen",
        "membres": "Mitglieder",
        "total_membres": "Mitglieder insgesamt",
        "voir": "Gruppe öffnen",
        "jeu": "Online-Spiel",
        "note": "Fehlt eine Gruppe?",
        "note_lien": "Schreib uns",
        "note_fin": " und sie kommt auf die Karte.",
        "vide": "Zurzeit ist keine Gruppe aufgeführt.",
        "z_monde": "Weltweit",
        "bulle_participants": "Teilnehmer",
        "alt": "Weltkarte der Crewbörsen: ein Boot je Gruppe",
    },
    "it": {
        "titre": "La borsa degli equipaggi",
        "retour": "← Il sito",
        "chapo": ("Il tuo prossimo compagno di equipaggio è già lì dentro e cerca una barca. {n} gruppi "
                  "Facebook dove nascono gli equipaggi — entri, ti presenti, ti imbarchi. Non prendiamo "
                  "nulla, non moderiamo nulla, non ci mettiamo in mezzo."),
        "annonce": ("Stiamo sviluppando un'applicazione di nuova generazione per la borsa degli equipaggi "
                    "— nel frattempo questi gruppi restano il posto migliore per imbarcarsi."),
        "carte": "Dove sono i gruppi",
        "liste": "I gruppi, uno per uno",
        "groupe": "Gruppo",
        "groupes": "gruppi Facebook",
        "membres": "Membri",
        "total_membres": "membri in totale",
        "voir": "Apri il gruppo",
        "jeu": "gioco online",
        "note": "Manca un gruppo?",
        "note_lien": "Scrivici",
        "note_fin": " e finisce sulla mappa.",
        "vide": "Nessun gruppo in elenco per il momento.",
        "z_monde": "Tutto il mondo",
        "bulle_participants": "partecipanti",
        "alt": "Mappa del mondo delle borse degli equipaggi: una barca per gruppo",
    },
    "es": {
        "titre": "La bolsa de tripulantes",
        "retour": "← El sitio",
        "chapo": ("Tu próximo tripulante ya está ahí dentro, buscando un barco. {n} grupos de Facebook "
                  "donde se forman las tripulaciones: entras, te presentas y embarcas. No cobramos nada, "
                  "no moderamos nada, no nos metemos en medio."),
        "annonce": ("Estamos desarrollando una aplicación de nueva generación para la bolsa de "
                    "tripulantes; mientras tanto, estos grupos siguen siendo el mejor sitio para embarcar."),
        "carte": "Dónde están los grupos",
        "liste": "Los grupos, uno por uno",
        "groupe": "Grupo",
        "groupes": "grupos de Facebook",
        "membres": "Miembros",
        "total_membres": "miembros en total",
        "voir": "Abrir el grupo",
        "jeu": "juego en línea",
        "note": "¿Falta un grupo?",
        "note_lien": "Escríbenos",
        "note_fin": " y entrará en el mapa.",
        "vide": "Ningún grupo en la lista por ahora.",
        "z_monde": "Todo el mundo",
        "bulle_participants": "participantes",
        "alt": "Mapamundi de las bolsas de tripulantes: un barco por grupo",
    },
    "pt": {
        "titre": "A bolsa de tripulantes",
        "retour": "← O site",
        "chapo": ("O seu próximo tripulante já está lá dentro, à procura de um barco. {n} grupos do "
                  "Facebook onde se formam tripulações: entra, apresenta-se e embarca. Não cobramos nada, "
                  "não moderamos nada, não nos metemos no meio."),
        "annonce": ("Estamos a desenvolver uma aplicação de nova geração para a bolsa de tripulantes; até "
                    "lá, estes grupos continuam a ser o melhor sítio para embarcar."),
        "carte": "Onde estão os grupos",
        "liste": "Os grupos, um a um",
        "groupe": "Grupo",
        "groupes": "grupos do Facebook",
        "membres": "Membros",
        "total_membres": "membros no total",
        "voir": "Abrir o grupo",
        "jeu": "jogo online",
        "note": "Falta um grupo?",
        "note_lien": "Escreva-nos",
        "note_fin": " e ele entra no mapa.",
        "vide": "Nenhum grupo na lista de momento.",
        "z_monde": "Mundo inteiro",
        "bulle_participants": "participantes",
        "alt": "Mapa-múndi das bolsas de tripulantes: um barco por grupo",
    },
}

# Parti « le tableau », écrit avec les variables du socle. Les règles de la carte remplacent
# `site_blocks.CARTE_CSS` (peau sombre) ; le balisage de la carte, lui, reste celui de `site_blocks`.
CSS = """
.enveloppe h2{font-size:20px;border-top:3px solid var(--encre);padding-top:.9rem;margin:2.2rem 0 .9rem}
.retour{display:inline-block;color:var(--etiquette);text-decoration:none;font-size:14px;margin-bottom:.8rem}
.enveloppe .chapo{margin:1rem 0}
.annonce{max-width:62ch;background:var(--bande);border-top:3px solid var(--encre);padding:.8rem 1rem;font-size:14.5px;color:var(--encre)}
.enveloppe .nombres{grid-template-columns:repeat(2,minmax(0,1fr));max-width:34rem;margin:1.4rem 0 0}
.nombre.cle b{color:var(--bleu)}
.table-groupes{width:100%;border-collapse:collapse;font-size:15px}
.table-groupes th{text-align:left;font-size:11.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;
  color:var(--etiquette);border-bottom:1.5px solid var(--encre);padding:.4rem .6rem}
.table-groupes td{border-bottom:1px solid var(--filet);padding:.7rem .6rem;vertical-align:middle}
.table-groupes tbody tr:hover{background:var(--bande)}
.table-groupes .nb{text-align:right;white-space:nowrap}
.table-groupes strong{font-weight:700;letter-spacing:-.02em;overflow-wrap:anywhere}
.table-groupes small{display:block;font-size:12.5px;color:var(--etiquette)}
.table-groupes a{display:inline-block;color:var(--encre);font-size:13.5px;font-weight:650;text-underline-offset:3px;padding:.4rem 0}
.table-groupes .lien{text-align:right}
.vide{border:1.5px solid var(--filet);background:var(--bande);padding:2rem 1.1rem;margin:1.6rem 0 0}
.vide p{margin:0;color:var(--encre)}
.note{margin-top:1.6rem;font-size:14px}
.note a{color:var(--encre)}
.planisphere{position:relative}
.mer-carte{position:relative;border:1.5px solid var(--filet)}
.mer-carte>img{display:block;width:100%;height:auto;filter:invert(1) grayscale(1)}
.planisphere .pt-b{position:absolute;transform:translate(-50%,-50%);width:22px;height:22px;display:block;
  line-height:0;z-index:7;text-decoration:none;color:var(--encre);transition:transform .18s}
.planisphere .pt-b>svg{width:22px;height:22px;display:block}
.planisphere .pt-b.icone>img{width:20px;height:20px;border-radius:2px;object-fit:cover}
.planisphere .pt-b:hover,.planisphere .pt-b:focus-visible{transform:translate(-50%,-50%) scale(1.35);z-index:9}
.planisphere .liens-bourses{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:6}
.liens-bourses .lien-fond{stroke:var(--blanc);stroke-width:3;fill:none;vector-effect:non-scaling-stroke}
.liens-bourses .lien-trait{stroke:var(--encre);stroke-width:1.2;fill:none;stroke-dasharray:3.2 2.4;vector-effect:non-scaling-stroke}
.liens-bourses circle{fill:var(--encre);stroke:var(--blanc);stroke-width:1;vector-effect:non-scaling-stroke}
.planisphere .bulle{position:absolute;left:50%;bottom:calc(100% + 8px);transform:translateX(-50%);display:grid;gap:2px;
  width:max-content;max-width:200px;padding:6px 9px;background:var(--blanc);border:1.5px solid var(--encre);
  line-height:1.25;color:var(--encre);visibility:hidden;pointer-events:none}
.planisphere .bulle b{font-size:11px}
.planisphere .bulle .zone,.planisphere .bulle i{font-size:10px;font-style:normal;color:var(--etiquette)}
.planisphere .pt-b:hover .bulle,.planisphere .pt-b:focus-visible .bulle{visibility:visible}
.planisphere .pt-b.bord-g .bulle{left:0;transform:none}
.planisphere .pt-b.bord-d .bulle{left:auto;right:0;transform:none}
.planisphere .pt-b.bas .bulle{top:calc(100% + 8px);bottom:auto}
.planisphere .pt-b.errant{transition:left 8s ease-in-out,top 8s ease-in-out,transform .18s}
.planisphere .pt-b.derive{transition:left 20s ease-in-out,top 20s ease-in-out,transform .18s}
.planisphere .pt-b.promenade{transition:left 22s linear,top 22s linear,transform .18s}
.planisphere .pt-b.promenade.vif{transition:left 9s linear,top 9s linear,transform .18s}
.planisphere .pt-b.errant.promenade{transition:left 8s ease-in-out,top 8s ease-in-out,transform .18s}
.encart-france{position:absolute;right:.7rem;bottom:.7rem;width:min(250px,40%);aspect-ratio:1000/632;
  background:var(--blanc);border:1.5px solid var(--encre);z-index:8}
.encart-france .fond{position:absolute;inset:0;width:100%;height:100%}
.encart-france .fond .cote{fill:none;stroke:var(--etiquette);stroke-width:4;stroke-linejoin:round}
.encart-france .fond .terre{fill:none;stroke:var(--etiquette);stroke-width:9;stroke-linecap:round;opacity:.35}
.planisphere .encart-france .pt-b,.planisphere .encart-france .pt-b>svg{width:16px;height:16px}
.encart-france .titre-fr{display:none}
@media (max-width:700px){.encart-france{position:relative;right:auto;bottom:auto;width:100%;margin:.6rem 0 0}}
@media (max-width:560px){
  .table-groupes thead{display:none}
  .table-groupes tr{display:grid;grid-template-columns:minmax(0,1fr) auto;border-bottom:1px solid var(--filet);padding:.5rem 0}
  .table-groupes td{border:0;padding:.15rem .2rem}
  .table-groupes td.lien{grid-column:1/-1;text-align:left}
}
@media (prefers-reduced-motion:reduce){.planisphere .pt-b{transition:none!important}}
"""


# Aucune adresse lisible dans une page publiée (règle du 25/11/2026) : le HTML ne porte que les deux
# morceaux, ce script les recolle au chargement. Sans JavaScript, le lien mène à /contact.html.
SCRIPT_COURRIEL = """<script>(function () {
  var liens = document.querySelectorAll('a.courriel[data-a][data-b]');
  for (var i = 0; i < liens.length; i++) {
    var a = liens[i], adresse = a.getAttribute('data-a') + '@' + a.getAttribute('data-b');
    var sujet = a.getAttribute('data-sujet');
    a.href = 'mailto:' + adresse + (sujet ? '?subject=' + encodeURIComponent(sujet) : '');
    a.title = adresse;
  }
})();</script>"""

JS = """<script>
(function(){
  var U = window.SM_PAGE_UI || {}, L = 'fr';
  try{ if(window.smLangue) L = window.smLangue(); }catch(e){}
  if(!U[L]) L = 'fr';
  function t(k){ return (U[L] && U[L][k]) || (U.fr && U.fr[k]) || ''; }
  function textes(){
    document.querySelectorAll('[data-t]').forEach(function(e){
      var v = t(e.dataset.t);
      if(v && e.dataset.n !== undefined) v = v.replace('{n}', e.dataset.n);
      if(v) e.textContent = v;
    });
    document.querySelectorAll('[data-ta]').forEach(function(e){ e.alt = t(e.dataset.ta); });
  }
  function choisir(v){
    if(window.smChoisirLangue) window.smChoisirLangue(v);
    L = (v === 'auto' && window.smLangue) ? window.smLangue() : v;
    if(!U[L]) L = 'fr';
    document.documentElement.lang = (v === 'bzh') ? 'br' : L;
    textes();
    document.querySelectorAll('#langues button').forEach(function(b){
      b.setAttribute('aria-pressed', String(b.dataset.lang === v));
    });
  }
  document.querySelectorAll('#langues button').forEach(function(b){
    b.addEventListener('click', function(){ choisir(b.dataset.lang); });
  });
  textes();
})();
</script>"""


def _nombre(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def _json_script(obj) -> str:
    """JSON posé dans un <script> : jamais échappé en HTML (sinon les guillemets deviennent &quot;
    et le script lit des clés brutes — vu le 26/11/2026), seulement le `</` qui fermerait la balise."""
    import json
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _carte(bourses: list[dict], alt: str) -> str:
    """La carte de `site_blocks`, repeinte aux valeurs du socle (ses bateaux portent l'ancienne peau)."""
    v = tete_page.peau().VALEURS
    teintes = {"#e23a3e": v["encre"], "#08131f": v["encre"], "#f2f5f8": v["blanc"], "#d9e0e7": v["bande"],
               "#9db2c6": v["filet"], "#c8873f": v["etiquette"]}

    def repeindre(h: str) -> str:
        for ancienne, neuve in teintes.items():
            h = h.replace(ancienne, neuve)
        return h.replace('<span class="zone">Monde entier</span>',
                         '<span class="zone" data-t="z_monde">Monde entier</span>')

    # Les repères sont placés en % de `.mer-carte` : l'encart, passé dessous sur téléphone, ne les décale pas.
    return ('<div class="planisphere"><div class="mer-carte">'
            f'<img src="carte-monde.png" width="1000" height="500" alt="{H.escape(alt, quote=True)}" data-ta="alt">'
            f"{repeindre(site_blocks.marques_bourses(bourses))}</div>"
            f"{repeindre(site_blocks.encart_france(bourses))}</div>")


def _tableau(bourses: list[dict], f: dict) -> str:
    lignes = []
    for b in bourses:
        zone = site_blocks._zone(b).strip()
        gens = int(b.get("membres") or 0)
        lien = clics_sortants.lien(b["lien"], "bourse")
        sous = ""
        if b.get("jeu"):
            sous = f'<small data-t="jeu">{H.escape(f["jeu"])}</small>'
        elif zone:
            cle = ' data-t="z_monde"' if zone == "Monde entier" else ""
            sous = f"<small{cle}>{H.escape(zone)}</small>"
        lignes.append(
            f'<tr><td><strong>{H.escape(b["groupe"])}</strong>{sous}</td>'
            f'<td class="nb">{_nombre(gens) if gens else ""}</td>'
            f'<td class="lien"><a href="{H.escape(lien, quote=True)}" rel="nofollow noopener" '
            f'title="{H.escape(b["groupe"], quote=True)}">'
            f'<span data-t="voir">{H.escape(f["voir"])}</span> ↗</a></td></tr>')
    return (f'<table class="table-groupes"><thead><tr><th data-t="groupe">{f["groupe"]}</th>'
            f'<th class="nb" data-t="membres">{f["membres"]}</th><th></th></tr></thead>'
            f'<tbody>{"".join(lignes)}</tbody></table>')


def construire(dossier: Path | None = None, groupes: list[dict] | None = None) -> str:
    """La page entière. `groupes` : pour maquetter un autre état (liste vide) sans toucher à la donnée."""
    import accueil_2026
    import jsonld
    from lexique_page import verification_posee
    from peau_d5_cours import _racine_css

    lus = site_blocks.bourses() if groupes is None else groupes
    bourses = [b for b in lus if b.get("groupe") and b.get("lien")]
    # Les plus gros d'abord : c'est là qu'on a le plus de chances de trouver une place.
    bourses.sort(key=lambda b: (-(int(b.get("membres") or 0)), b.get("groupe") or ""))
    total = sum(int(b.get("membres") or 0) for b in bourses)
    f = UI["fr"]
    P = tete_page.peau()

    def t(cle: str, balise: str, classe: str = "") -> str:
        c = f' class="{classe}"' if classe else ""
        return f'<{balise}{c} data-t="{cle}">{H.escape(f[cle])}</{balise}>'

    if bourses:
        seo_titre = f"Bourse aux équipiers : {len(bourses)} groupes Facebook pour embarquer | Sailing More"
        seo_desc = (f"La carte des groupes Facebook où l'on trouve un équipier ou un bateau : "
                    f"{len(bourses)} groupes, {_nombre(total)} membres. Léman, France, Atlantique, Pacifique, "
                    "Caraïbes, monde entier.")
        contenu = (f'<p class="chapo" data-t="chapo" data-n="{len(bourses)}">'
                   f'{H.escape(f["chapo"].format(n=len(bourses)))}</p>'
                   + t("annonce", "p", "annonce")
                   + f'<div class="nombres"><div class="nombre cle"><b>{len(bourses)}</b>{t("groupes", "span")}</div>'
                   f'<div class="nombre"><b>{_nombre(total)}</b>{t("total_membres", "span")}</div></div>'
                   + t("liste", "h2") + _tableau(bourses, f)
                   + t("carte", "h2") + _carte(bourses, f["alt"]))
    else:
        seo_titre = "Bourse aux équipiers | Sailing More"
        seo_desc = "La bourse aux équipiers de Sailing More."
        contenu = f'<div class="vide">{t("vide", "p")}</div>'

    adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
    corps = (P.entete(adresses, site_blocks.selecteur_langue(site_blocks.LANGUES),
                      ("stages.html", "<span>Stages de voile</span>"), actif="Bourse aux équipiers")
             + accueil_2026._scripts_partages()
             + '<main class="enveloppe">'
             f'<a class="retour" href="/" data-t="retour">{H.escape(f["retour"])}</a>'
             + t("titre", "h1") + contenu
             + f'<p class="note">{t("note", "span")} '
             '<a class="courriel" href="/contact.html" data-a="hello" data-b="sailingmore.fr" '
             f'data-sujet="Bourse aux équipiers" data-t="note_lien">{f["note_lien"]}</a>'
             f'{t("note_fin", "span")}</p>'
             "</main>" + P.pied()
             + f"<script>window.SM_PAGE_UI={_json_script(UI)};</script>"
             + (site_blocks.CARTE_JS if bourses else "") + SCRIPT_COURRIEL + JS)
    return tete_page.document(PAGE, seo_titre, seo_desc, corps, donnees=jsonld.page_simple(PAGE, f["titre"]),
                              verification=verification_posee(dossier / PAGE) if dossier else "",
                              css=_racine_css() + CSS)


def ecrire_page(dossier: Path) -> int:
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / PAGE).write_text(construire(dossier), encoding="utf-8")
    return len(site_blocks.bourses())


if __name__ == "__main__":
    site = Path(__file__).resolve().parents[1] / "projets/sailingmore/site"
    print(ecrire_page(site), "groupe(s) écrit(s)")
