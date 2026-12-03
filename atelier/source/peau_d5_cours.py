#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La famille `cours` au design D5, parti « la progression » (tâche 82, maquette pub/d5/cours-V2.html).

Passe appelée par `accueil_site.sortir_le_site`, après la dernière écriture des pages des cours (leçons,
sommaires, pavillons, permis, règles, simulateur) et avant le sitemap. Les générateurs gardent contenu,
adresses, ancres et exercices ; cette passe ne change que l'habillage.

- Les valeurs, la feuille, les icônes, la barre et le pied viennent de `tete_page.peau()` : ici seulement
  les règles de mise en page propres à la famille, écrites avec les variables tirées de `VALEURS`.
- Le <head> de référencement (titre, description, canonical, hreflang, JSON-LD, robots) n'est pas touché.
- Idempotente : une page déjà habillée (`MARQUE_D5`) est laissée telle quelle.

    python3 scripts/peau_d5_cours.py [dossier]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402

# Les mêmes motifs que la famille `cours` de `verifie_peau_d5.py`.
MOTIFS = ("cours.html", "cours-*.html", "pavillon-*.html", "permis-*.html",
          "regles-de-course.html", "simulateur.html", "regles-apercu.html")

# Les couleurs de l'ancienne peau, écrites dans des attributs ou des scripts de dessin : valeur D5 du socle.
_ANCIENNES = {"#e23a3e": "bleu", "#0f2a3c": "encre", "#0f2438": "encre", "#0b1d2a": "encre"}

CSS = """
:root{--gris:var(--etiquette);--ivoire:var(--encre);--rouge:var(--bleu);--panneau:var(--blanc);
  --teal:var(--bleu);--creme:var(--encre);--trait:var(--filet);--h-entete:calc(var(--avis-top,6rem) + 1.6rem)}
[hidden]{display:none!important}
[id]{scroll-margin-top:calc(var(--h-entete) + .8rem)}
.page,main{max-width:1100px;margin:0 auto;padding:2.2rem 1.3rem 3rem}
.page main{padding:0}
.page h1,main h1{margin:.4rem 0 1rem}
.page h2,main h2{font-size:22px;margin:2rem 0 .8rem}
.page h3,main h3{font-size:16px;letter-spacing:-.02em;margin:1.2rem 0 .4rem;line-height:1.25}
.page p,.page li,main p,main li{max-width:68ch}
.page a,main a{text-underline-offset:3px}
.intro,.chapo{font-size:17.5px;max-width:62ch}
.note,.rev-intro,.src,.avert{font-size:13.5px;color:var(--etiquette)}
summary{cursor:pointer;color:var(--encre);font-weight:650}
details{margin:.6rem 0}
img{max-width:100%}
table{border-collapse:collapse;width:100%;font-size:14.5px;margin:1rem 0}
th{text-align:left;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette);
  border-bottom:2px solid var(--encre);padding:.6rem .5rem}
td{border-bottom:1px solid var(--filet);padding:.65rem .5rem;vertical-align:top;text-align:left}
button,select,input{font:inherit}

/* La progression : les familles se suivent, les leçons sont numérotées dans l'ordre où on les apprend. */
.entree{counter-reset:etape lecon;margin:1.8rem 0}
.entree .famille{counter-increment:etape;border-top:3px solid var(--encre);padding-top:.9rem;margin:0 0 2rem}
.entree .famille h3{font-size:22px;margin:0}
.entree .famille h3::before{content:counter(etape);color:var(--bleu);font-size:14px;font-weight:800;margin-right:.7rem}
.entree .sous-fam{font-size:14.5px;margin:.3rem 0 .8rem}
.case:not(:has(svg)){grid-template-columns:1fr}
.entree .case{counter-increment:lecon;grid-template-columns:24px 1fr}
.entree .case>svg{display:none}
.entree .case>*{grid-column:2}
.entree .case::before{content:counter(lecon,decimal-leading-zero);grid-column:1;grid-row:1/span 3;font-size:11px;
  font-weight:800;color:var(--bleu);padding-top:.2rem}
.entree .case .v{color:var(--etiquette);font-size:12px}
.cases{margin:0 0 .6rem}
.sommaire{border-top:3px solid var(--encre);background:var(--bande);padding:.9rem 1.1rem;margin:1.4rem 0}
.sommaire ol{margin:.4rem 0 0;padding-left:1.5rem}
.sommaire li{margin:.25rem 0}

/* Une leçon. */
.chap{border-top:3px solid var(--encre);padding-top:.9rem;margin:2rem 0}
.chap h1{font-size:clamp(26px,4.4vw,40px)}
.chap .no{display:block;font-size:13px;font-weight:800;letter-spacing:.08em;color:var(--bleu);margin-bottom:.4rem}
.chap h2 .no{display:inline-block;min-width:2rem;margin:0}
.regles ul{list-style:none;padding:0}
a.regle,span.regle{display:inline-block;font-size:12px;color:var(--encre);border:1px solid var(--filet);padding:0 .4rem;
  margin-right:.3rem;text-decoration:none;white-space:nowrap}
.exo{background:var(--bande);padding:.2rem 1.1rem .8rem;margin:1.4rem 0}
.encart-stage{border:1.5px solid var(--filet);padding:.2rem 1.1rem .6rem;margin:1.6rem 0}
a.cta-stage{display:inline-block;background:var(--encre);color:var(--blanc);text-decoration:none;font-size:13.5px;
  font-weight:650;padding:.55rem 1rem}
a.haut-lien{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--etiquette);text-decoration:none}
.cours-nav{display:grid;grid-template-columns:1fr auto 1fr;gap:.8rem;align-items:center;border-top:1px solid var(--filet);
  border-bottom:1px solid var(--filet);padding:.8rem 0;margin:1.6rem 0;font-size:14px}
.cours-nav a[rel="next"]{text-align:right;font-weight:750}

/* Les schémas des bateaux et les scènes dessinées : tracés clairs, sur un panneau à l'encre. */
.schemas{margin-top:.6rem}
.schema{margin:.7rem 0 0;max-width:44rem;padding:0;list-style:none}
ol.schema{display:flex;flex-wrap:wrap;gap:1.3rem}
ol.schema>li{flex:1 1 11rem;max-width:15rem;margin:0}
figure.schema{max-width:16rem}
.schema figure{margin:0}
.schema figcaption{margin:.35rem 0 0;font-size:12.5px;color:var(--texte);line-height:1.45}
.schema .n{display:inline-block;min-width:1.15rem;text-align:center;margin-right:.25rem;background:var(--encre);
  color:var(--blanc);border-radius:50%;font-size:11px;font-weight:700}
svg.sc{display:block;width:100%;height:auto;background:var(--encre);--gris:var(--filet);--ivoire:var(--blanc)}
.sc .sc-t{fill:none;stroke:var(--blanc);stroke-width:1.6}
.sc .sc-td{fill:none;stroke:var(--filet);stroke-width:1.6;stroke-dasharray:4 3}
.sc .sc-f{opacity:.4}
.sc .sc-lien{fill:none;stroke:var(--filet);stroke-width:1;stroke-dasharray:1 3}
.sc .sc-z{fill:none;stroke:var(--filet);stroke-width:1;stroke-dasharray:2 4;opacity:.6}
.sc .sc-m{fill:var(--encre);stroke:var(--bleu);stroke-width:2.4}
.sc .sc-x{fill:none;stroke:var(--bleu);stroke-width:2.4;stroke-linecap:round}
.sc-v{fill:none;stroke:var(--filet);stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.sc .sc-pri{color:var(--blanc)}
.sc .sc-ev{color:var(--filet)}
.sc .sc-fant{color:var(--filet);opacity:.35}
.schemas-bateaux{border:1.5px solid var(--filet);padding:.9rem 1.1rem;margin:1.4rem 0}
.schemas-bateaux h2{margin:0 0 .3rem;font-size:18px}
.schemas-bateaux summary{display:flex;justify-content:space-between;gap:.8rem;padding:.6rem 0;border-top:1px solid var(--filet);list-style:none}
.schemas-bateaux summary small{display:block;font-weight:400;font-size:12px;color:var(--etiquette)}
.schemas-bateaux .sb-intro,.schemas-bateaux .sb-note,.schemas-bateaux figcaption{font-size:12.5px;color:var(--etiquette)}
.schemas-bateaux details[open] .bs-fleche{display:inline-block;transform:rotate(90deg)}
.schemas-bateaux figure{margin:.1rem 0 .9rem}
.schemas-bateaux img{display:block;width:100%;height:auto;background:var(--encre)}

/* La procédure de départ. */
.hcours{border:1.5px solid var(--filet);padding:1.2rem;margin:1.4rem 0}
.hcours h3{margin:0 0 1.6rem}
.hcours .hwrap{display:flex;flex-wrap:wrap;gap:3rem;align-items:center;padding:0 2.5rem}
@property --a{syntax:'<angle>';inherits:true;initial-value:0deg}
.hcours .cadran{--a:0deg;position:relative;flex:none;width:min(17rem,60vw);aspect-ratio:1;border-radius:50%;
  background:conic-gradient(var(--bleu) 0 var(--a),var(--bande) var(--a) 288deg,var(--filet) 288deg 360deg);transition:--a .9s ease-in-out}
.hcours .rep{position:absolute;inset:-2.2rem;display:flex;justify-content:center;align-items:flex-start;pointer-events:none}
.hcours .rep>span{font-size:12px;font-weight:800;white-space:nowrap}
.hcours .marque{position:absolute;inset:0;transform:rotate(var(--a))}
.hcours .marque::before{content:"";position:absolute;left:50%;top:0;width:5px;height:3rem;background:var(--blanc);transform:translateX(-50%)}
.hcours .centre{position:absolute;inset:3rem;background:var(--blanc);border-radius:50%;display:flex;flex-direction:column;
  align-items:center;justify-content:center;gap:.25rem;text-align:center}
.hcours .grand{font-size:2.3rem;font-weight:800;letter-spacing:-.03em;line-height:1}
.hcours .petit,.hcours .petit2{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--etiquette)}
.hcours .droite{flex:1 1 15rem;min-width:0}
.hcours .reperes{list-style:none;margin:0;padding:0}
.hcours .reperes li{display:grid;grid-template-columns:3rem 1fr;gap:.7rem;padding:.5rem 0;border-bottom:1px solid var(--filet);font-size:14px}
.hcours .reperes i{font-style:normal;font-weight:800}
.hcours .legende,.hcours .demo{font-size:12.5px;color:var(--etiquette);margin:.8rem 0 0}
.hcours .rejouer{margin-top:.9rem;background:var(--encre);color:var(--blanc);border:0;padding:.55rem 1.1rem;font-weight:650;cursor:pointer}
@media(max-width:34rem){.hcours .hwrap{padding:0 1.6rem;gap:2.4rem}}

/* Exercices et simulateur. */
.exo-sim{border:1.5px solid var(--filet);padding:1rem;margin:1.6rem 0}
.entete-sc{display:flex;justify-content:space-between;align-items:baseline;gap:.6rem;font-size:11.5px;letter-spacing:.1em;
  text-transform:uppercase;color:var(--etiquette);margin:.4rem 0}
.badge{font-weight:800;color:var(--encre)}
#scene,[id$="-scene"]{max-width:44rem}
svg.sc.nuit,svg.pan{background:var(--encre)}
svg.pan{display:block;width:150px;height:52px;margin:.5rem 0 0}
.q{font-size:18px;font-weight:650;color:var(--encre);margin:1rem 0 .6rem}
.page .rep[id],.exo-sim .rep,.page .nav,.exo-sim .nav,.page .filtres{display:flex;flex-wrap:wrap;gap:.5rem;
  align-items:center;order:0;flex:none;overflow:visible;font-size:14px}
.page .nav,.exo-sim .nav{margin-top:.9rem}
.rep button,.exo-sim .nav button,.page .nav button,.page .filtres button,.page .filtres select,.puce,.actifs button,.video-lire,.lecture{
  background:var(--blanc);color:var(--texte);border:1.5px solid var(--filet);border-radius:2px;padding:.45rem .8rem;font-size:13.5px;cursor:pointer}
.rep button:hover,.nav button:hover,.puce:hover{border-color:var(--bleu)}
.page .filtres button[aria-pressed="true"],.puce[aria-pressed="true"],.puce[aria-expanded="true"]{border-color:var(--encre);color:var(--encre);font-weight:750}
.rep button.bon{background:var(--encre);border-color:var(--encre);color:var(--blanc)}
.rep button.bon::before{content:"\\2713\\00a0"}
.rep button.mal{border-style:dashed;text-decoration:line-through;color:var(--etiquette)}
.corr{margin:1rem 0;padding:.9rem 1rem;border-left:3px solid var(--encre);background:var(--bande)}
.corr b{display:block;margin-bottom:.2rem}
.score{margin-left:auto;font-size:13px;color:var(--etiquette)}
.page .pied,.exo-sim .pied{display:block;border:0;padding:0;margin-top:1.4rem;font-size:12.5px;color:var(--etiquette)}
.entete-claude{display:none}
.filet{border-top:3px solid var(--encre);width:3.4rem;margin:.8rem 0 1.2rem}

/* Les règles de course. */
.panneau{margin:0}
.recherche{position:sticky;top:var(--h-entete);z-index:20;background:var(--blanc);padding:.8rem 0;border-bottom:1px solid var(--filet)}
.champ{display:flex;align-items:center;gap:.6rem;border:1.5px solid var(--filet);padding:.6rem .8rem}
.champ:focus-within{border-color:var(--bleu)}
.champ input{flex:1;min-width:0;border:0;outline:0;background:transparent;color:var(--encre)}
.champ svg{flex:0 0 auto;width:18px;height:18px}
.page .filtres{position:relative;margin-top:.6rem}
.etiq{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--etiquette)}
.som-p{position:absolute;left:0;top:calc(100% + .3rem);z-index:45;width:min(52rem,100%);max-height:60vh;overflow-y:auto;
  background:var(--blanc);border:1.5px solid var(--encre);padding:.6rem}
.actifs{display:none;flex-wrap:wrap;gap:.35rem;align-items:center;margin-top:.6rem;font-size:13px}
.actifs.on{display:flex}
.actifs button::after{content:"\\00a0\\00d7"}
.actifs button.tout::after{content:""}
.compte{font-size:13px;color:var(--etiquette);margin:.9rem 0 .2rem}
.groupe h2{border-top:3px solid var(--encre);padding-top:.9rem}
.groupe h2 span{color:var(--etiquette);margin-left:.5rem;font-weight:600}
article.regle{padding:.9rem 0 .9rem .8rem;border-bottom:1px solid var(--filet);border-left:3px solid transparent}
article.regle:target{border-left-color:var(--bleu);background:var(--bande)}
article.regle h3{margin:0}
article.regle h3 a{color:var(--encre);text-decoration:none}
.regle .num{display:inline-block;min-width:4.6rem;font-size:11.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette)}
.regle .resume{margin:.3rem 0 0;font-size:14.5px}
.regle details{border-left:2px solid var(--filet);padding-left:.8rem;max-width:44rem}
.regle .renvois,.regle .sanction,.regle .credit,.video-tiers{font-size:12.5px;color:var(--etiquette);margin:.5rem 0 0}
.regle .renvois a{margin-right:.6rem}
.regle .seq{display:grid;gap:.1rem;margin:.9rem 0 .2rem}
.regle .seq-etape{display:grid;grid-template-columns:4.4rem minmax(0,1fr);gap:.6rem;align-items:center}
.regle .seq-etape span,.regle .seq-fleche{font-size:11px;color:var(--etiquette)}
.regle .seq-seul .seq-etape{grid-template-columns:1fr}
.regle .seq-seul .seq-etape span{display:none}
.regle .seq-svg{display:block;width:100%;max-width:320px;height:auto;background:var(--encre)}
.regle .cadre{position:relative;padding-top:56.25%;margin-top:.6rem;background:var(--encre)}
.regle .cadre iframe,.video iframe{border:0}
.regle .cadre iframe{position:absolute;inset:0;width:100%;height:100%}
.video iframe{display:block;width:100%;max-width:32rem;aspect-ratio:16/9}
.vide{padding:3rem 0;color:var(--etiquette)}

/* Pavillons et VHF. */
.pav-inline{height:1em;width:auto;vertical-align:-2px;margin:0 .12em;border:1px solid var(--filet)}
.pav-mot{text-decoration:none;white-space:nowrap}
.pav-mot img{border:1px solid var(--filet);vertical-align:-6px;margin-right:.25em}
.pav-groupe h3{text-transform:uppercase;letter-spacing:.06em;color:var(--etiquette);font-size:12px}
.pav-grille{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:.5rem}
.pav-carte{display:flex;flex-direction:column;align-items:center;gap:.15rem;border:1.5px solid var(--filet);padding:.5rem .25rem;
  text-decoration:none;color:var(--encre)}
.pav-carte:hover{border-color:var(--bleu)}
.pav-carte img{width:100%;height:auto;max-height:56px;object-fit:contain}
.pav-carte span{font-size:11.5px;color:var(--etiquette);text-align:center;line-height:1.15}
.pav-signaux ul{list-style:none;padding:0}
.pav-signaux li{display:flex;gap:.6rem;align-items:flex-start;margin:.6rem 0}
.pav-signaux img{flex:0 0 40px;border:1px solid var(--filet)}
.canal,.appel-mot,.alpha-l{font-weight:750;white-space:nowrap}
.pav-alpha,.vhf-canaux,.vhf-appels{overflow-x:auto}
.pav-alpha .alpha-n{white-space:nowrap}
.pav-alpha .alpha-img{width:56px}
.pav-alpha .alpha-img img{height:1.6em;width:auto;border:1px solid var(--filet)}
.pav-fiche{display:flex;flex-wrap:wrap;gap:1.6rem;align-items:flex-start;margin:1.2rem 0;border-top:3px solid var(--encre);padding-top:1.2rem}
.pav-fiche dl{margin:0;flex:1 1 20rem;min-width:0;max-width:34rem}
dt{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--etiquette);margin-top:.8rem}
dd{margin:.15rem 0 0}
.pav-grande{max-width:100%;height:auto;border:1.5px solid var(--filet)}
.pav-en{border-top:1px solid var(--filet);padding-top:.8rem;margin-top:1.6rem;font-size:14px}
.pav-nav{margin:1.8rem 0;font-size:14px}

/* Les permis. */
.langues-p{display:flex;flex-wrap:wrap;gap:.3rem .9rem;list-style:none;padding:0;font-size:14px}
.langues-p a{display:inline-block;padding:.4rem 0}
.langues-p a[aria-current]{font-weight:750;color:var(--encre)}
main .sommaire{display:flex;flex-wrap:wrap;gap:.3rem .9rem;list-style:none}
.statut{display:inline-block;border:1.5px solid var(--encre);padding:.1rem .55rem;font-size:13px;font-weight:700}
.fiche{border-top:3px solid var(--encre);padding-top:.8rem;margin:1.8rem 0}
.src a{overflow-wrap:anywhere}
#stages-proches{margin:2rem auto!important}

@media (max-width:640px){
  .page,main{padding:1.4rem .9rem 2.4rem}
  .cours-nav{grid-template-columns:1fr}
  .cours-nav a[rel="next"]{text-align:left}
  .recherche{position:static}
  .regle .num{display:block}
  table{font-size:13px}
  th,td{padding:.5rem .35rem}
  td[data-l]::before{content:attr(data-l);display:block;font-size:11px;font-weight:800;letter-spacing:.06em;
    text-transform:uppercase;color:var(--etiquette)}
  table:has(td[data-l]) thead{display:none}
  table:has(td[data-l]) tbody,table:has(td[data-l]) tr,td[data-l]{display:block}
  table:has(td[data-l]) tr{border-top:3px solid var(--encre);background:var(--bande);margin-bottom:.7rem}
}
"""

_SCRIPT = re.compile(r"(<script\b[^>]*>.*?</script>)", re.S | re.I)
_STYLE = re.compile(r"<style\b[^>]*>.*?</style>[ \t]*\n?", re.S | re.I)
_MER = re.compile(r"<!--mer-debut-->.*?<!--mer-fin-->\n?", re.S)
_MER_HAUT = re.compile(r'<div class="mer-fond mer-fond-commandes">\s*<div class="choix"[^>]*></div>\s*</div>')
_COPY = re.compile(r"<!--cr-debut-->.*?<!--cr-fin-->\n?", re.S)
_BARRE = re.compile(r'<header class="entete">.*?</header>', re.S)
_SPRITE = re.compile(r'<svg\b[^>]*>\s*(?:<defs>)?\s*<symbol id="i-.*?</svg>', re.S)
_SCRIPT_MENU = re.compile(r"<script>\s*\(function\(\)\{\s*var d = document\.querySelector\('\.entete \.menu-d'\);.*?</script>", re.S)


def _racine_css() -> str:
    return ":root{" + ";".join(f"--{k}:{v}" for k, v in tete_page.peau().VALEURS.items()) + "}"


def _barre(ancienne: str, chemin: str) -> str:
    """La barre D5 du socle ; de l'ancienne on garde le sélecteur de langue et le sommaire de la langue."""
    import site_blocks  # noqa: PLC0415
    P = tete_page.peau()
    adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
    lg = re.search(r'<div class="lg">.*?</div>', ancienne, re.S)
    boutons = re.search(r'<div class="langues" id="langues"[^>]*>.*?</div>', ancienne, re.S)
    selecteur = (lg[0] if lg else "") + (boutons[0] if boutons else "")
    actif = "Permis en Europe" if chemin.startswith("permis-") else "Cours théoriques"
    barre = P.entete(adresses, selecteur, ("stages.html", "<span>Stages de voile</span>"), actif=actif)
    sommaire = re.search(r'href="(cours-(?:en|de|it|es|pt)\.html)"', ancienne)
    if sommaire:
        barre = barre.replace('href="cours.html"', f'href="{sommaire[1]}"')
    return barre


def habiller(html: str, chemin: str) -> str:
    """Une page de la famille, de l'ancienne peau à la peau D5."""
    P = tete_page.peau()
    html = _COPY.sub("", html)       # le pied du socle porte déjà le ©
    if P.MARQUE_D5 in html:
        return html
    html = _MER.sub("", html)
    html = _MER_HAUT.sub("", html)
    # les feuilles de l'ancienne peau : toutes celles du document, jamais le contenu d'un script
    html = "".join(m if i % 2 else _STYLE.sub("", m) for i, m in enumerate(_SCRIPT.split(html)))
    html = _SCRIPT_MENU.sub("", html)
    html = _SPRITE.sub("", html).replace('"#i-voilier"', '"#i-sailboat"')
    html = _BARRE.sub(lambda m: _barre(m[0], chemin), html, count=1)
    html = re.sub(r'<meta name="theme-color"[^>]*>', "", html)
    html = re.sub(r"<html\b([^>]*)>", lambda m: f"<html{m[1]} {P.REPERE}>", html, count=1)
    tete = (f'{P.MARQUE_D5}<meta name="theme-color" content="{P.VALEURS["blanc"]}">'
            f'<style id="peau-d5">{_racine_css()}{P.CSS}{CSS}</style>')
    html = html.replace("</head>", tete + "</head>", 1)
    html = re.sub(r"<body\b[^>]*>", lambda m: m[0] + P.SPRITE, html, count=1)
    fin = html.rfind("</body>")
    html = html[:fin].rstrip() + "\n" + P.pied() + "\n" + html[fin:]
    for ancienne, nom in _ANCIENNES.items():
        html = re.sub(ancienne, P.VALEURS[nom], html, flags=re.I)
        html = re.sub("%23" + ancienne[1:], "%23" + P.VALEURS[nom][1:], html, flags=re.I)
    # l'encart breton, posé par script : mêmes retouches que l'accueil D5
    html = (html.replace("#0e2338", P.VALEURS["bande"]).replace("#e8eef4;font-size", P.VALEURS["encre"] + ";font-size")
            .replace("rgba(255,255,255,.16)", P.VALEURS["filet"]))
    return html.replace("École de voile en ligne", "Sailing More")


def passer(site: Path = tete_page.SITE) -> dict:
    vues = sorted({f for motif in MOTIFS for f in site.glob(motif)})
    touchees = 0
    for f in vues:
        avant = f.read_text(encoding="utf-8")
        apres = habiller(avant, f.name)
        if apres != avant:
            f.write_text(apres, encoding="utf-8")
            touchees += 1
    return {"vues": len(vues), "touchees": touchees}


if __name__ == "__main__":
    print(passer(Path(sys.argv[1]) if len(sys.argv) > 1 else tete_page.SITE))
