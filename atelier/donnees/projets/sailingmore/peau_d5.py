# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""La peau D5 de sailingmore.fr — LA source unique (tâche 49, 03/12/2026).

Les sept valeurs, la feuille, les icônes et leur sprite, la barre et le pied réels. Aucun générateur
ne recopie rien d'ici : il l'obtient par `tete_page.peau()` et écrit sa page par `tete_page.document()`.
L'atelier de design s'aligne sur ce fichier, jamais l'inverse. Charte : CHARTE-D5.md.
"""
from __future__ import annotations

import json
from pathlib import Path

# La marque que les passes d'habillage de l'ancienne peau reconnaissent pour sauter la page.
MARQUE_D5 = '<meta name="sm-peau" content="d5">'
# Le repère posé sur <html>, que mesure `scripts/verifie_peau_d5.py`.
REPERE = 'data-peau="d5"'

# Les sept valeurs de CHARTE-D5.md, pas une de plus ; un seul accent : `bleu`.
VALEURS = {
    "encre": "#0b0b0c", "texte": "#41454b", "etiquette": "#6b7076", "bleu": "#1c46ff",
    "filet": "#e6e6e8", "bande": "#f4f5f7", "blanc": "#ffffff",
}

# --------------------------------------------------------------------------- feuille
CSS = """
*{box-sizing:border-box}
body{margin:0;background:#ffffff;color:#0b0b0c;font:400 16px/1.5 ui-sans-serif,system-ui,'Helvetica Neue',Arial,sans-serif;
  font-variant-numeric:tabular-nums}
a{color:#1c46ff}
h1,h2{margin:0;line-height:1.1;letter-spacing:-.035em;font-weight:800}
h1{font-size:clamp(30px,5.6vw,54px);max-width:22ch;text-wrap:balance}
p{margin:0 0 .8rem;color:#41454b}
svg.ic{fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto;vertical-align:-4px}
a:focus-visible,button:focus-visible,select:focus-visible{outline:2px solid #1c46ff;outline-offset:2px}
.entete{display:flex;align-items:center;gap:.7rem 1.2rem;flex-wrap:wrap;padding:.8rem 1.3rem;border-bottom:1.5px solid #e6e6e8;
  background:#ffffff;position:sticky;top:0;z-index:50}
.marque{font-weight:800;font-size:17px;letter-spacing:-.05em;text-decoration:none;color:#0b0b0c}
.marque span{color:#1c46ff}
.lg{margin-left:auto}
.lg>span{display:none}
.lg select{font:inherit;font-size:13px;color:#0b0b0c;background:#ffffff;border:1.5px solid #e6e6e8;border-radius:2px;padding:.35rem .4rem;max-width:11rem}
.nav-cta{display:inline-flex;align-items:center;gap:.38rem;background:#0b0b0c;color:#ffffff;text-decoration:none;font-size:13.5px;
  font-weight:650;padding:.5rem .9rem}
.nav{order:5;flex:0 0 100%;display:flex;flex-wrap:wrap;gap:.45rem 1.1rem;font-size:14px}
.nav a{display:inline-flex;align-items:center;gap:.38rem;color:#6b7076;text-decoration:none;white-space:nowrap}
.nav a:hover{color:#1c46ff}
.nav a.sous-page{font-size:.86em;margin-left:-.45rem;padding-left:.5rem;border-left:1.5px solid #e6e6e8}
.avis-construction{position:sticky;top:var(--avis-top,6rem);z-index:29;display:flex;align-items:center;justify-content:center;
  height:var(--h-avis,1.6rem);margin:0;padding:0 .6rem;overflow:hidden;background:#f4f5f7;color:#0b0b0c;
  border-bottom:1.5px solid #e6e6e8;font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
.avis-construction span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.avis-construction span[hidden]{display:none}
.enveloppe{max-width:1100px;margin:0 auto;padding:2.2rem 1.3rem 3rem}
.chapo{font-size:17.5px;max-width:54ch;margin:1rem 0 1.8rem}
.etiquette{font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#6b7076;margin:0 0 .8rem}
.portes{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:.8rem;margin:0 0 2rem}
.portes h2{grid-column:1/-1;font-size:20px}
.porte{display:block;border-top:3px solid #0b0b0c;background:#f4f5f7;padding:1.1rem 1.1rem 1.3rem;text-decoration:none;color:#0b0b0c}
.porte:hover{border-top-color:#1c46ff}
.porte .pico{display:flex;width:40px;height:40px;align-items:center;justify-content:center;border:1.5px solid #e6e6e8;background:#ffffff;margin-bottom:.7rem}
.porte small{display:block;font-size:11px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#1c46ff}
.porte b{display:block;font-size:20px;letter-spacing:-.03em;line-height:1.2;margin:.4rem 0 .35rem}
.porte .f{display:block;font-size:13.5px;color:#41454b}
.cases{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:.6rem;margin:0 0 .6rem}
.case{display:grid;grid-template-columns:24px 1fr;gap:.15rem .7rem;align-content:start;border:1.5px solid #e6e6e8;border-radius:2px;
  padding:.85rem .95rem;text-decoration:none;color:#0b0b0c}
.case:hover{border-color:#1c46ff;background:#f4f5f7}
.case svg{color:#6b7076;grid-row:span 3;margin-top:.1rem}
.case b{font-size:16px;font-weight:700;letter-spacing:-.02em}
.case .l{font-size:13px;color:#6b7076}
.case .v{font-size:13px;font-weight:650;color:#0b0b0c;margin-top:.3rem}
.bloc-chiffres{border-top:3px solid #0b0b0c;padding-top:.9rem;margin-top:2.2rem}
.bloc-chiffres h2{font-size:20px}
.date{font-size:12.5px;color:#6b7076;margin:.3rem 0 .8rem}
.nombres{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem}
.nombre{border:1.5px solid #e6e6e8;padding:.9rem}
.nombre b{display:block;font-size:30px;font-weight:800;letter-spacing:-.045em;line-height:1;font-variant-numeric:tabular-nums}
.nombre span{display:block;font-size:12.5px;color:#41454b;margin-top:.35rem}
.nombre small{display:block;font-size:11.5px;color:#6b7076;margin-top:.25rem;line-height:1.35}
.liens-sobres{display:flex;flex-wrap:wrap;gap:.3rem 1.3rem;margin-top:2rem;font-size:14px}
.liens-sobres a{padding:.45rem 0}
#stages-proches{max-width:1100px!important;padding:0 1.3rem!important}
#stages-proches h2{letter-spacing:-.035em}
.cookies{position:fixed;left:1rem;right:1rem;bottom:1rem;z-index:60;max-width:62rem;margin:0 auto;display:flex;gap:1rem;
  align-items:center;justify-content:space-between;flex-wrap:wrap;background:#ffffff;border:1.5px solid #0b0b0c;padding:.8rem 1rem;font-size:13px}
.cookies p{margin:0}
.cookies button{background:#0b0b0c;color:#ffffff;border:0;padding:.55rem 1rem;font:inherit;font-weight:650;cursor:pointer}
#cookies[hidden]{display:none}
body:has(#cookies:not([hidden])) .pied{padding-bottom:7rem}
.pied{border-top:1.5px solid #e6e6e8;padding:2rem 1.3rem;font-size:13px;color:#6b7076;display:flex;flex-wrap:wrap;gap:.7rem 1.1rem}
.pied a{color:#6b7076}
.pied a:hover{color:#1c46ff}
.pied span{flex:0 0 100%}
@media (max-width:760px){
  .entete{padding:.55rem .9rem .5rem;gap:.4rem .5rem}
  .nav{flex-wrap:nowrap;overflow-x:auto;gap:.95rem;font-size:13px;padding:.2rem 0;scrollbar-width:none}
  .nav::-webkit-scrollbar{display:none}
  .nav a{flex:0 0 auto;min-height:32px}
  .lg select{max-width:5.5rem}
  .nav-cta{font-size:12px;padding:.4rem .55rem}
  .enveloppe{padding:1.4rem .9rem 2.4rem}
  h1{font-size:28px}
  .chapo{font-size:15.5px}
}
@media (max-width:520px){.nombres{grid-template-columns:1fr}}
"""


# --------------------------------------------------------------------------- icônes
# Vingt et un tracés (grille 24, trait 1,6).
ICONES = {
    'sailboat': '<path d="M12 4v12"/><path d="M13 6.5 18.5 15H13z"/><path d="M11 8 6 15h5z"/><path d="M3.5 15.5h17l-2.2 3.5H5.7z"/>',
    'ancre': '<circle cx="12" cy="4.6" r="1.9"/><path d="M12 6.5V19"/><path d="M8.2 9.4h7.6"/><path d="M4.2 14.2a8 8 0 0 0 15.6 0"/><path d="M4.2 14.2 2.5 12.6M4.2 14.2l2.4-.4M19.8 14.2l1.7-1.6M19.8 14.2l-2.4-.4"/>',
    'barre': '<circle cx="12" cy="12" r="7.2"/><circle cx="12" cy="12" r="2.1"/><path d="M12 4.8v3.4M12 15.8v3.4M4.8 12h3.4M15.8 12h3.4M6.9 6.9l2.4 2.4M14.7 14.7l2.4 2.4M17.1 6.9l-2.4 2.4M9.3 14.7l-2.4 2.4"/>',
    'bouee': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.4"/><path d="M7.6 7.6l2.4 2.4M14 14l2.4 2.4M16.4 7.6 14 10M10 14l-2.4 2.4"/>',
    'fanion': '<path d="M5 21V3.5"/><path d="M5 4.5h12.5l-3.6 4.6 3.6 4.6H5z"/>',
    'calendrier': '<rect x="3.8" y="5.8" width="16.4" height="14.4" rx="1.6"/><path d="M3.8 10.4h16.4"/><path d="M8.2 3.4v4M15.8 3.4v4"/><path d="M8.2 14.6h2.6M13.2 14.6h2.6"/>',
    'carte': '<path d="M12 21s7-6.3 7-11.2A7 7 0 1 0 5 9.8C5 14.7 12 21 12 21z"/><circle cx="12" cy="9.6" r="2.5"/>',
    'livre': '<path d="M4.2 5.6A2.6 2.6 0 0 1 6.8 3H19v15.2H7a2.8 2.8 0 0 0-2.8 2.8z"/><path d="M4.2 5.6v15.4"/><path d="M8.4 7.6h6.8M8.4 11h4.8"/>',
    'note': '<circle cx="8.6" cy="17.4" r="2.4"/><circle cx="16.6" cy="15.6" r="2.4"/><path d="M11 17.4V7.2l8-1.6v10"/>',
    'lexique': '<path d="M4.4 19.6 9.6 4.4h2.2l5.2 15.2"/><path d="M6.6 14.6h8.2"/><path d="M17.4 8.4h3.2M19 6.8v3.2"/>',
    'loupe': '<circle cx="10.8" cy="10.8" r="6.6"/><path d="M15.7 15.7 20.4 20.4"/>',
    'prix': '<path d="M3.4 12.2 12 3.6h7.2a1.2 1.2 0 0 1 1.2 1.2V12l-8.6 8.6z"/><circle cx="16.2" cy="7.8" r="1.5"/>',
    'horloge': '<circle cx="12" cy="12" r="8.2"/><path d="M12 7.4V12l3.2 2"/>',
    'niveau': '<path d="M4.6 19.4v-4M9.5 19.4v-7.4M14.4 19.4V8M19.3 19.4V4.6"/>',
    'fleche': '<path d="M4.6 12h14.2M13.4 6.6 19.4 12l-6 5.4"/>',
    'alerte': '<path d="M12 4.6 21 19.4H3L12 4.6Z"/><path d="M12 10v4.1"/><path d="M12 16.9h.01"/>',
    'regle': '<rect x="4" y="9.4" width="16" height="5.2" rx=".8"/><path d="M8 9.4v2.2M11 9.4v2.2M14 9.4v2.2M17 9.4v2.2"/>',
    'ecole': '<path d="M3.8 20.4V10.6L12 4.4l8.2 6.2v9.8"/><path d="M9.4 20.4v-5.6h5.2v5.6"/><path d="M12 4.4V1.6"/>',
    'vent': '<path d="M3.6 8.6h9.8a2.6 2.6 0 1 0-2.6-2.6"/><path d="M3.6 13.2h13a2.6 2.6 0 1 1-2.6 2.6"/><path d="M3.6 17.8h6.2"/>',
    'gilet': '<path d="M8.4 3.6h7.2l2.6 4.6v11.6h-3.4v-5.4h-5.6v5.4H5.8V8.2z"/><path d="M10.4 3.6v5.2M13.6 3.6v5.2"/>',
    'partager': '<circle cx="17.6" cy="5.6" r="2.6"/><circle cx="6.4" cy="12" r="2.6"/><circle cx="17.6" cy="18.4" r="2.6"/><path d="M8.8 10.7 15.3 6.9M8.8 13.3l6.5 3.8"/>',
}


def _symboles(paires) -> str:
    return ('<svg style="display:none" aria-hidden="true">'
            + "".join(f'<symbol id="i-{nom}" viewBox="0 0 24 24">{trace}</symbol>' for nom, trace in paires)
            + "</svg>")


SPRITE = _symboles(ICONES.items())


def icones_historiques() -> dict:
    """Les vingt noms que les pages pas encore basculées emploient (`voilier` = `sailboat`, sans
    `regle`). Mêmes tracés, même source. À retirer quand la dernière famille sera passée en D5."""
    return {("voilier" if k == "sailboat" else k): v for k, v in ICONES.items() if k != "regle"}


def sprite_historique() -> str:
    return _symboles(icones_historiques().items())


def ic(nom: str, classe: str = "", taille: int = 20) -> str:
    """Une icône du sprite, décorative : le mot voisin porte le sens."""
    return (f'<svg class="ic {classe}" width="{taille}" height="{taille}" viewBox="0 0 24 24" '
            f'aria-hidden="true"><use href="#i-{nom}"/></svg>')


# --------------------------------------------------------------------------- barre et pied
def _nb_chants() -> int:
    return len(json.loads((Path(__file__).resolve().parent / "chants-menu.json").read_text(encoding="utf-8")))


def nav() -> list[tuple[str, bool]]:
    """Les dix entrées dans l'ordre tranché le 26/11/2026 ; `True` = sous-page, en retrait."""
    return [
        ("Stages de voile", False),
        ("Team building à la voile", True),
        ("Comparatif team building", True),
        ("Calendrier des régates", False),
        ("Cours théoriques", False),
        ("Références", True),
        ("Permis en Europe", True),
        ("Bourse aux équipiers", False),
        ("Bateaux", False),
        ("Lexique", False),
        ("Ports du monde", False),
        ("Chants de marins", False),
        (f"Les {_nb_chants()} chants", True),
        ("Annonceurs", False),
        ("Qui sommes-nous ?", False),
    ]


NAV_IC = {"Stages de voile": "sailboat", "Calendrier des régates": "fanion",
          "Cours théoriques": "livre", "Bourse aux équipiers": "bouee", "Bateaux": "barre",
          "Lexique": "lexique", "Ports du monde": "carte", "Chants de marins": "note",
          "Annonceurs": "partager", "Qui sommes-nous ?": "ecole"}


def entete(adresses: dict, selecteur: str, bouton: tuple[str, str], prefixe: str = "",
           actif: str = "") -> str:
    """La barre D5. `adresses` : titre -> fichier (`site_blocks.MENU_PAGES`) ; la sous-page « Les N
    chants » n'a pas d'adresse propre : elle mène à la page des chants. `bouton` : (fichier, libellé
    HTML). `prefixe` : « ../ » depuis un sous-dossier."""
    liens = ""
    for titre, sous in nav():
        fichier = adresses.get(titre, "chants-de-marin.html")
        retrait = ' class="sous-page"' if sous else ""
        courant = ' aria-current="page"' if titre == actif else ""
        liens += (f'<a href="{prefixe}{fichier}"{retrait}{courant}>'
                  f'{ic(NAV_IC.get(titre, "fleche"), "", 13 if sous else 17)}<span>{titre}</span></a>')
    return ('<header class="entete"><a class="marque" href="/" aria-label="Sailing More, retour à l’accueil">'
            'Sailing<span>More</span></a>'
            + selecteur
            + f'<a class="nav-cta" href="{prefixe}{bouton[0]}">{ic("sailboat", "", 17)}{bouton[1]}</a>'
            + f'<nav class="nav" aria-label="Toutes les pages du site">{liens}</nav></header>')


_PIED = [("stages.html", "Stages · Courses"), ("regates.html", "Régates · Regattas"),
         ("cours.html", "Cours · Lessons"), ("cours-regles-de-course.html", "Règles · Rules"),
         ("lexique.html", "Lexique · Glossary"), ("mentions-legales.html", "Mentions légales · Legal notice"),
         ("confidentialite.html", "Confidentialité · Privacy"),
         ("delete.html", "Suppression de données · Data deletion")]


def pied(prefixe: str = "") -> str:
    liens = "".join(f'  <a href="{prefixe}{h}">{n}</a>\n' for h, n in _PIED)
    return f'<footer class="pied">\n{liens}  <span>© 2026 Sailing More</span>\n</footer>'
