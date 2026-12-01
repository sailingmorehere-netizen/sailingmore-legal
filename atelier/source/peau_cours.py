#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Peau D5 des cours, parti V2 « la progression d'abord » (tâche 17, 01/12/2026).

Seule source de l'habillage : mêmes couleurs que la peau D5 des régates (regates_page.CSS_D5).
Tout tient dans le <head> : aucun texte ajouté, aucune leçon retouchée à la main.
  - sommaire : les familles de cours sont des étapes numérotées, reliées par un rail ;
  - leçon : jauge de position et numéro « 12 / 24 », calculés depuis le numéro du chapitre.
Idempotent. Appelé à la fin de decoupe_cours.py et d'accueil_site.py (après la feuille d'équilibre).
Revenir en arrière : retirer les deux appels, puis reconstruire.

    python3 scripts/peau_cours.py            # habille projets/sailingmore/site
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "projets" / "sailingmore" / "site"

CSS = """
body{--bleu:#1c46ff;--rouge:#1c46ff;--panneau:#fff;--ivoire:#0b1220;--gris:#475067;background:#f5f7fc;color:#0b1220}
body .mer-fond{display:none}
body .page{padding-top:1.4rem}
body .page h1{color:#0b1220;font-weight:800;text-transform:none;letter-spacing:-.025em}
body .page h2,body .page h3{color:#0b1220}
body .page .intro,body .page .note,body .page .rev-intro,body .page summary,body .page a.haut-lien{color:#475067}
body .page a{color:#1c46ff}
body .page .note a,body .page .chap a:not(.regle):not(.haut-lien),body .page .sommaire a{color:#1c46ff;text-decoration-color:#9fb0ff}
body .page .chap,body .page .sommaire,body .page .schemas-bateaux{background:#fff;border:1px solid #dde2ee;border-radius:8px}
body .page .sommaire summary{color:#0b1220}
body .page a.regle,body .page span.regle{color:#0b1220;border-color:#8a93ab}
body .page a.regle:hover{border-color:#1c46ff}
body .page .exo{border-top-color:#c3cada}
body .page .encart-stage{background:#e8edff;border-left-color:#1c46ff;border-radius:0 8px 8px 0}
body .page a.cta-stage{background:#1c46ff;border-color:#1c46ff;color:#fff;text-decoration:none;min-height:44px;line-height:32px}
body .page .cours-nav a{color:#1c46ff;text-decoration-color:#9fb0ff;padding:.5rem 0}

/* Progression, sommaire : une étape par famille, dans l'ordre de lecture. */
body .page .entree{counter-reset:etape}
body .page .entree .famille{counter-increment:etape;position:relative;margin:0;padding:0 0 1.8rem 3rem}
body .page .entree .famille::before{content:counter(etape);position:absolute;left:0;top:0;width:2rem;height:2rem;
  border-radius:50%;background:#1c46ff;color:#fff;font-weight:800;font-size:.95rem;line-height:2rem;text-align:center}
body .page .entree .famille:not(:last-child)::after{content:"";position:absolute;left:calc(1rem - 1px);top:2.3rem;bottom:.3rem;width:2px;background:#9fb0ff}
body .page .entree .famille h3{font-size:1.1rem;font-weight:800;letter-spacing:0;text-transform:none;line-height:2rem}
body .page .entree .sous-fam{color:#475067}
body .page a.case{background:#fff;border:1px solid #dde2ee;border-radius:8px;color:#0b1220}
body .page a.case:hover,body .page a.case:focus-visible{background:#f0f3ff;border-color:#1c46ff}
body .page a.case:focus-visible{outline:2px solid #1c46ff}
body .page a.case svg{color:#1c46ff}
body .page a.case b{color:#0b1220}
body .page a.case span.l{color:#475067}
body .page a.case .v{color:#1c46ff}

/* Progression, leçon : le numéro du chapitre en grand (le total et la jauge sont posés par page). */
body .page .chap .no{color:#1c46ff;font-weight:800;font-variant-numeric:tabular-nums}
body .page .chap h1 .no{display:block;font-size:1rem;margin-bottom:.2rem}

/* Les schémas, le simulateur et le bloc des stages proches sont dessinés pour un fond marine : ils le gardent. */
body .page svg.sc{--gris:#9db2c6;--ivoire:#eef3f7;--rouge:#e23a3e}
body .page .schema figcaption{color:#26304a}
body .page .schema .n{background:#1c46ff;color:#fff}
body .page .exo-sim{--gris:#9db2c6;--ivoire:#eef3f7;--rouge:#e23a3e;background:#0a1a2b;color:#eef3f7;border-color:#0a1a2b;border-radius:8px}
body .page .exo-sim h2,body .page .exo-sim h3{color:#eef3f7}
body .page .exo-sim summary{color:#9db2c6}
body .page .exo-sim a{color:#eef3f7}
body .page .schemas-bateaux summary{border-top-color:#dde2ee;color:#0b1220}
body .page .schemas-bateaux figcaption a{color:#1c46ff}
body #stages-proches:not([hidden]){background:#0b1220;color:#eef3f7}
body .copyright-site{color:#475067!important}
@media (max-width:600px){
  body .page .entree .famille{padding-left:2.5rem}
  body .page .entree .famille::before{width:1.8rem;height:1.8rem;line-height:1.8rem}
  body .page .entree .famille:not(:last-child)::after{left:calc(.9rem - 1px);top:2.1rem}
}
"""

BALISE = re.compile(r'<style id="peau-cours">.*?</style>\n?', re.S)
NUMERO = re.compile(r'<h1><span class="no">(\d+)</span>')
CASE_CHAPITRE = re.compile(r'<a class="case" href="[^"#]+#ch(\d+)-[a-z]{2}"')


def total_chapitres(dossier: Path) -> int:
    """Le plus grand numéro de chapitre que le sommaire français propose."""
    sommaire = dossier / "cours.html"
    if not sommaire.exists():
        return 0
    return max((int(n) for n in CASE_CHAPITRE.findall(sommaire.read_text(encoding="utf-8"))), default=0)


def habiller_page(html: str, total: int) -> str:
    html = BALISE.sub("", html)
    if "</head>" not in html:
        return html
    css = CSS
    # Une leçon d'un chapitre par page a son numéro dans le h1 ; sommaires, révision et glisses n'en ont pas.
    m = NUMERO.search(html)
    if m and total and int(m.group(1)) <= total:
        pct = round(100 * int(m.group(1)) / total)
        css += ('body .page .chap{position:relative;overflow:hidden;padding-top:1.5rem}\n'
                'body .page .chap::before{content:"";position:absolute;left:0;right:0;top:0;height:6px;'
                'background:linear-gradient(90deg,#1c46ff %d%%,#dde2ee %d%%)}\n'
                'body .page .chap h1 .no::after{content:" / %d";color:#475067;font-weight:400}\n' % (pct, pct, total))
    return html.replace("</head>", '<style id="peau-cours">' + css + "</style>\n</head>", 1)


def habiller(dossier: Path = SITE) -> int:
    """Habille `cours.html` et `cours-*.html` ; rend le nombre de pages portant la peau."""
    total = total_chapitres(dossier)
    fait = 0
    for page in sorted([*dossier.glob("cours.html"), *dossier.glob("cours-*.html")]):
        avant = page.read_text(encoding="utf-8")
        apres = habiller_page(avant, total)
        if apres != avant:
            page.write_text(apres, encoding="utf-8")
        fait += 'id="peau-cours"' in apres
    return fait


if __name__ == "__main__":
    print(f"peau des cours : {habiller()} page(s), {total_chapitres(SITE)} chapitres")
