#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La famille `divers` au design D5, parti « la fiche » (tâche 84) : qui sommes-nous, pages légales,
compte, favoris, merci, 404, adresses redirigées (carte, jeu), aperçu des schémas et stories.

Passe appelée par `accueil_site.sortir_le_site` après la dernière écriture de ces pages et avant le
sitemap, et par `site_story_du_jour` pour la story du soir. Les générateurs gardent texte, adresses,
formulaires et scripts ; cette passe ne change que l'habillage. Le texte des mentions légales n'est
pas touché.

- Valeurs, feuille, icônes, barre et pied : `tete_page.peau()`. Ici, des règles de mise en page
  écrites avec les variables tirées de `VALEURS`.
- Le <head> de référencement (titre, description, canonical, hreflang, JSON-LD, robots) n'est pas touché.
- Idempotente. Une page déjà habillée voit seulement sa feuille rafraîchie (les pages légales
  reviennent habillées de la sortie : c'est leur seule source).

    python3 scripts/peau_d5_divers.py [dossier]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tete_page  # noqa: E402
from peau_d5_cours import (_ANCIENNES, _BARRE, _COPY, _MER, _SCRIPT, _SCRIPT_MENU,  # noqa: E402
                           _SPRITE, _STYLE, _racine_css)

# Les mêmes motifs que la famille `divers` de `verifie_peau_d5.py`.
MOTIFS = ("qui-sommes-nous.html", "mentions-legales.html", "confidentialite.html", "delete.html",
          "merci.html", "jeux.html", "carte.html", "404.html", "connexion.html", "inscription.html",
          "mon-compte.html", "mes-favoris.html", "apercu-schemas.html", "stories/*.html")

# Les feuilles écrites par script (comptes-ui.js, favoris-ui.js) datent du fond sombre : sans les
# règles préfixées `html[data-peau]`, les champs s'écriraient en blanc sur blanc.
CSS = """
[hidden]{display:none!important}
.page,.boite{max-width:760px;margin:0 auto;padding:2.2rem 1.3rem 3rem}
.page h1,.boite h1{margin:.8rem 0 1.4rem;border-bottom:3px solid var(--encre);padding-bottom:1.1rem;max-width:none;
  overflow-wrap:break-word}
.page h2{font-size:20px;margin:2.2rem 0 .7rem;padding-top:1rem;border-top:1.5px solid var(--filet)}
.page h3{font-size:16px;letter-spacing:-.02em;margin:1.3rem 0 .4rem}
.page p,.page li{max-width:68ch;overflow-wrap:break-word}
.page li{margin:.3rem 0;color:var(--texte)}
.page ul,.page ol{padding-left:1.2rem}
.page a{text-underline-offset:3px}
.page small,.note{font-size:13px;color:var(--etiquette)}
.page table{border-collapse:collapse;width:100%;font-size:14.5px;margin:1rem 0}
.page th{text-align:left;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette);
  border-bottom:2px solid var(--encre);padding:.6rem .5rem}
.page td{border-bottom:1px solid var(--filet);padding:.65rem .5rem;vertical-align:top}
.page hr{border:0;border-top:1.5px solid var(--filet);margin:2rem 0}
a.retour{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;
  color:var(--etiquette);text-decoration:none;padding:.3rem 0}
.page .filet{display:none}
.intro{font-size:17.5px;max-width:54ch}

/* Nous écrire. */
.contact{margin-top:2.4rem;background:var(--bande);border-top:3px solid var(--encre);padding:1rem 1.1rem 1.2rem}
.page .contact h2{border:0;padding:0;margin:0 0 .6rem}
.kit-form{display:grid;gap:.8rem;margin-top:.8rem}
.kit-form label{display:grid;gap:.3rem;font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--etiquette)}
.kit-form input,.kit-form textarea{font:inherit;font-size:16px;color:var(--encre);background:var(--blanc);
  border:1.5px solid var(--filet);border-radius:2px;padding:.6rem .7rem;width:100%}
.kit-form input:focus,.kit-form textarea:focus{outline:2px solid var(--bleu);outline-offset:1px}
.kit-form textarea{min-height:8rem;resize:vertical}
.kit-form .miel{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.kit-form button{justify-self:start;font:inherit;font-size:13.5px;font-weight:650;background:var(--encre);color:var(--blanc);
  border:0;border-radius:2px;min-height:40px;padding:.55rem 1.1rem;cursor:pointer}
.page .pied{padding:1.2rem 0 0;margin-top:2.4rem}

/* Compte et favoris. */
html[data-peau] .cpt-page .cpt-verite,html[data-peau] .fav-page .fav-verite{color:var(--texte);background:var(--bande);
  border:0;border-top:3px solid var(--encre);padding:.9rem 1.1rem}
html[data-peau] .cpt-page label{font-size:11px;font-weight:800;color:var(--etiquette)}
html[data-peau] .cpt-page input{color:var(--encre);background:var(--blanc);border:1.5px solid var(--filet);border-radius:2px;
  padding:.5rem .7rem;min-height:40px}
html[data-peau] .cpt-page input:focus{outline:2px solid var(--bleu);outline-offset:1px}
html[data-peau] .cpt-page small{color:var(--etiquette)}
html[data-peau] .cpt-btn,html[data-peau] .page .fav-btn{font-size:13.5px;font-weight:650;letter-spacing:0;text-transform:none;
  color:var(--encre);background:var(--blanc);border:1.5px solid var(--filet);border-radius:2px;padding:.45rem .9rem;min-height:40px}
html[data-peau] .cpt-page form .cpt-btn{background:var(--encre);border-color:var(--encre);color:var(--blanc)}
html[data-peau] .cpt-btn:hover,html[data-peau] .page .fav-btn:hover{border-color:var(--bleu)}
html[data-peau] .cpt-msg,html[data-peau] .fav-msg{color:var(--texte)}
html[data-peau] .cpt-msg.err{color:var(--encre);font-weight:750;border-left:3px solid var(--encre);padding-left:.7rem}
html[data-peau] .cpt-bloc,html[data-peau] .fav-page li{border-color:var(--filet)}

/* La page introuvable. */
.boite .code{font-size:clamp(64px,16vw,128px);font-weight:800;letter-spacing:-.05em;line-height:1;color:var(--encre);margin:0}
.boite .code span{color:var(--bleu)}
.boite .filet{display:none}
.boite>a{display:inline-block;background:var(--encre);color:var(--blanc);text-decoration:none;font-size:13.5px;font-weight:650;
  padding:.65rem 1.1rem;margin-top:.8rem}

/* Une story : la date, la première image, puis les feuilles numérotées. */
.page:has(.grille){max-width:1100px}
figure.ouverture{margin:1.6rem 0 2rem}
figure.ouverture img{display:block;width:100%;max-width:26rem;height:auto;border:1.5px solid var(--filet)}
figure.ouverture figcaption{font-size:12.5px;color:var(--etiquette);margin-top:.5rem}
.grille{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:.8rem;border-top:3px solid var(--encre);padding-top:1rem}
.feuille{position:relative;display:block;border:1.5px solid var(--filet);background:var(--bande)}
.feuille:hover{border-color:var(--bleu)}
.feuille img{display:block;width:100%;height:auto}
.feuille .num{position:absolute;top:0;left:0;background:var(--encre);color:var(--blanc);font-size:12px;font-weight:800;padding:.2rem .55rem}
.retour-bas{margin-top:2rem}

/* L'aperçu des schémas. */
article.regle{max-width:760px;margin:0 auto;padding:1rem 1.3rem;border-bottom:1px solid var(--filet)}
article.regle h3{margin:0 0 .4rem}
.regle .num{font-size:11.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--etiquette);margin-right:.6rem}
.regle .seq{display:grid;gap:.1rem;margin:.9rem 0 .2rem}
.regle .seq-etape{display:grid;grid-template-columns:4.4rem minmax(0,1fr);gap:.6rem;align-items:center}
.regle .seq-etape span,.regle .seq-fleche{font-size:11px;color:var(--etiquette)}
.regle .seq-seul .seq-etape{grid-template-columns:1fr}
.regle .seq-seul .seq-etape span{display:none}
.regle .seq-svg{display:block;width:100%;max-width:320px;height:auto;background:var(--encre)}
.regle .lecture{font:inherit;font-size:13.5px;background:var(--blanc);color:var(--encre);border:1.5px solid var(--filet);
  padding:.45rem .8rem;cursor:pointer}
.regle .cadre{position:relative;padding-top:56.25%;margin-top:.6rem;background:var(--encre)}
.regle .cadre iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.regle .credit{font-size:12px;color:var(--etiquette)}

@media (max-width:640px){
  .page,.boite{padding:1.4rem .9rem 2.4rem}
  .page table{font-size:13px}
  .grille{grid-template-columns:repeat(2,minmax(0,1fr))}
}
"""

_FEUILLE = re.compile(r'<style id="peau-d5">.*?</style>', re.S)
_RESERVE = re.compile(r'<div class="bord-reserve"[^>]*></div>')
_COMMANDES = '<div class="mer-fond mer-fond-commandes">'
_DIV = re.compile(r"<div\b|</div>")
_PIED = re.compile(r'<footer class="pied">.*?</footer>', re.S)


def _feuille() -> str:
    return f'<style id="peau-d5">{_racine_css()}{tete_page.peau().CSS}{CSS}</style>'


def _sans_commandes(html: str) -> str:
    """Retire chaque tableau de bord du bateau en entier (div imbriquées comprises)."""
    while _COMMANDES in html:
        debut = html.index(_COMMANDES)
        profondeur = 0
        for m in _DIV.finditer(html, debut):
            profondeur += -1 if m[0] == "</div>" else 1
            if not profondeur:
                html = html[:debut] + html[m.end():]
                break
        else:
            break
    return html


def _propre(html: str) -> str:
    """Hors scripts : les `</div>` orphelins et les centaines de lignes vides empilées par les
    constructions passées (404 et pages légales)."""
    morceaux = _SCRIPT.split(html)
    profondeur = 0

    def solde(m):
        nonlocal profondeur
        if m[0] != "</div>":
            profondeur += 1
        elif profondeur:
            profondeur -= 1
        else:
            return ""
        return m[0]

    for i in range(0, len(morceaux), 2):
        morceaux[i] = re.sub(r"\n(?:[ \t]*\n){2,}", "\n\n", _DIV.sub(solde, morceaux[i]))
    return "".join(morceaux)


def _barre(ancienne: str, chemin: str, prefixe: str) -> str:
    """La barre D5 du socle ; de l'ancienne on garde le sélecteur de langue."""
    import site_blocks  # noqa: PLC0415
    P = tete_page.peau()
    adresses = {titre: fichier for fichier, titre, _ in site_blocks.MENU_PAGES}
    lg = re.search(r'<div class="lg">.*?</div>', ancienne, re.S)
    boutons = re.search(r'<div class="langues" id="langues"[^>]*>.*?</div>', ancienne, re.S)
    selecteur = (lg[0] if lg else "") + (boutons[0] if boutons else "")
    actif = "Qui sommes-nous ?" if chemin == "qui-sommes-nous.html" else ""
    return P.entete(adresses, selecteur, ("stages.html", "<span>Stages de voile</span>"),
                    prefixe=prefixe, actif=actif)


def habiller(html: str, chemin: str) -> str:
    """Une page de la famille, de l'ancienne peau à la peau D5. `chemin` : relatif au site."""
    P = tete_page.peau()
    html = _COPY.sub("", html)       # le pied du socle porte déjà le ©
    # La 404 est servie à n'importe quelle profondeur : ses liens partent de la racine.
    prefixe = "/" if chemin == "404.html" else "../" if chemin.startswith("stories/") else ""
    if P.MARQUE_D5 in html:          # feuille, barre et pied suivent le socle, le contenu ne bouge pas
        html = _FEUILLE.sub(lambda m: _feuille(), html, count=1)
        html = _BARRE.sub(lambda m: _barre(m[0], chemin, prefixe), html, count=1)
        return _PIED.sub(lambda m: P.pied(prefixe), html, count=1)
    redirection = 'http-equiv="refresh"' in html
    html = _RESERVE.sub("", _sans_commandes(_MER.sub("", html)))
    html = "".join(m if i % 2 else _STYLE.sub("", m) for i, m in enumerate(_SCRIPT.split(html)))
    html = _SPRITE.sub("", _SCRIPT_MENU.sub("", html))
    avait_barre = bool(_BARRE.search(html))
    html = _BARRE.sub(lambda m: _barre(m[0], chemin, prefixe), html, count=1)
    html = re.sub(r'<meta name="theme-color"[^>]*>', "", html)
    html = re.sub(r"<html\b([^>]*)>", lambda m: f"<html{m[1]} {P.REPERE}>", html, count=1)
    tete = f'{P.MARQUE_D5}<meta name="theme-color" content="{P.VALEURS["blanc"]}">{_feuille()}'
    html = html.replace("</head>", tete + "</head>", 1)
    if not redirection:
        ajout = P.SPRITE + ("" if avait_barre else _barre("", chemin, prefixe))
        html = re.sub(r"<body\b[^>]*>", lambda m: m[0] + ajout, html, count=1)
    fin = html.rfind("</body>")
    pied = '<p class="date" style="padding:0 1.3rem">© 2026 Sailing More</p>' if redirection else P.pied(prefixe)
    html = html[:fin].rstrip() + "\n" + pied + "\n" + html[fin:]
    for ancienne, nom in _ANCIENNES.items():
        html = re.sub(ancienne, P.VALEURS[nom], html, flags=re.I)
        html = re.sub("%23" + ancienne[1:], "%23" + P.VALEURS[nom][1:], html, flags=re.I)
    return _propre(html).replace("École de voile en ligne", "Sailing More")


def passer(site: Path = tete_page.SITE) -> dict:
    vues = sorted({f for motif in MOTIFS for f in site.glob(motif)})
    touchees = 0
    for f in vues:
        avant = f.read_text(encoding="utf-8")
        apres = habiller(avant, f.relative_to(site).as_posix())
        if apres != avant:
            f.write_text(apres, encoding="utf-8")
            touchees += 1
    return {"vues": len(vues), "touchees": touchees}


if __name__ == "__main__":
    print(passer(Path(sys.argv[1]) if len(sys.argv) > 1 else tete_page.SITE))
