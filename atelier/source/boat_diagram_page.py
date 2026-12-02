#!/usr/bin/env python3
"""Construit `boat-diagram.html` (tâche 84) : la nomenclature en anglais, avec les planches du cours.

Remplace `bateaux.html` (301 posée dans site/.htaccess). Les planches sont `images/schemas/*.webp`
(1400 px, plans de chantier annotés) : une seule source, le dossier. Plus aucun dessin vectoriel
`sailingmore-nomenclature-*`.

    python3 scripts/boat_diagram_page.py          # écrit site/boat-diagram.html
"""
import html
import struct
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = RACINE / "projets" / "sailingmore" / "site"
sys.path.insert(0, str(Path(__file__).resolve().parent))
URL = "https://sailingmore.fr"
LANGUES = ["fr", "en", "de", "it", "es", "pt"]

# (fichier sans extension, titre, légende). Ordre : dériveurs et quillards, puis foils, puis grands multicoques, puis principes.
PLANCHES = [
    ("x35", "X35 — one-design keelboat", "Hull, keel, rudder, mast, rigging and sails of a 35 ft racing keelboat."),
    ("surprise", "Surprise — family cruiser-racer", "Parts of the Surprise, the classic 7.6 m cruiser-racer."),
    ("hobie-16", "Hobie 16 — beach catamaran", "Hulls, trampoline, crossbars, mast and sails of a beach catamaran."),
    ("laser", "Laser (ILCA) — single-handed dinghy", "Hull, daggerboard, rudder, mast, boom and sail controls."),
    ("49er", "49er — skiff", "Hull, wings, mast and rigging of the Olympic skiff."),
    ("planche-a-voile", "Windsurfer (iQFOiL class)", "Board, fin, mast, boom and sail of a windsurfer."),
    ("formula-kite", "Formula Kite", "Kite, bar, lines, board and foil."),
    ("wingfoil", "Wingfoil", "Wing, board, mast and foil."),
    ("imoca", "IMOCA 60 — foiling monohull", "Hull, foils, keel, rig and deck of an IMOCA 60."),
    ("ultim", "Ultim — giant trimaran", "Main hull, floats, foils, beams and rig of an Ultim trimaran."),
    ("portance", "How a sail produces lift", "Lift and drag on a sail and a foil."),
    ("allures", "Points of sail", "Wind direction and the boat's headings relative to it."),
]


def _dims(p: Path):
    """Largeur et hauteur d'un WebP sans bibliothèque (VP8, VP8L, VP8X)."""
    d = p.read_bytes()[:40]
    k = d[12:16]
    if k == b"VP8X":
        return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
    if k == b"VP8L":
        v = struct.unpack("<I", d[21:25])[0]
        return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
    if k == b"VP8 ":
        return struct.unpack("<HH", d[26:30])[0] & 0x3FFF, struct.unpack("<HH", d[26:30])[1] & 0x3FFF
    return 1400, 1000


CSS = """
body{margin:0;background:#fff;color:#0b0b0c;font-family:ui-sans-serif,system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;line-height:1.5}
.page{max-width:68rem;margin:0 auto;padding:1.6rem 1.2rem 4rem}
h1{font-size:clamp(30px,5.6vw,54px);line-height:1.05;margin:.6rem 0 .4rem;font-weight:800;letter-spacing:-.035em}
.chapo{color:#41454b;font-size:17.5px;max-width:60ch;margin:0 0 1.6rem}
a{color:#1c46ff}
.toc{display:flex;flex-wrap:wrap;gap:.4rem .6rem;margin:0 0 2rem;padding:0;list-style:none}
.toc a{display:inline-block;border:1.5px solid #e6e6e8;padding:.5rem .8rem;text-decoration:none;color:#41454b}
section{margin:0 0 3rem;scroll-margin-top:4rem}
h2{font-size:1.5rem;margin:0 0 .6rem}
figure{margin:0}
figure img{display:block;width:100%;height:auto;border:1.5px solid #e6e6e8}
figcaption{color:#6b7076;font-size:.95rem;margin-top:.5rem}
"""


def page() -> str:
    import site_blocks
    sect = []
    toc = []
    for i, (f, titre, legende) in enumerate(PLANCHES):
        chemin = SITE / "images" / "schemas" / f"{f}.webp"
        w, h = _dims(chemin)
        toc.append(f'<li><a href="#{f}">{html.escape(titre.split(" — ")[0])}</a></li>')
        lazy = "" if i == 0 else ' loading="lazy"'
        sect.append(
            f'<section id="{f}"><h2>{html.escape(titre)}</h2><figure>'
            f'<a href="images/schemas/{f}.webp"><img src="images/schemas/{f}.webp" width="{w}" height="{h}" '
            f'alt="{html.escape(titre + ". " + legende, quote=True)}"{lazy} decoding="async"></a>'
            f'<figcaption>{html.escape(legende)} Every term links to the <a href="lexique.html">glossary</a>.</figcaption>'
            f'</figure></section>')
    titre = "Boat diagrams — parts of a sailboat, dinghy, catamaran and foiler | Sailing More"
    desc = ("Annotated boat diagrams: X35, Surprise, Hobie 16, Laser, 49er, windsurfer, kite, wingfoil, "
            "IMOCA and Ultim. The course plates, with every part named in English.")
    og = f"{URL}/images/schemas/{PLANCHES[0][0]}.webp"
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{html.escape(titre)}</title>'
        f'<link rel="canonical" href="{URL}/boat-diagram.html">'
        f'<meta name="description" content="{html.escape(desc, quote=True)}">'
        '<meta property="og:type" content="website"><meta property="og:site_name" content="Sailing More">'
        f'<meta property="og:title" content="{html.escape(titre, quote=True)}"><meta property="og:description" content="{html.escape(desc, quote=True)}">'
        f'<meta property="og:url" content="{URL}/boat-diagram.html"><meta property="og:image" content="{og}">'
        '<meta name="twitter:card" content="summary_large_image">'
        f'<style>{site_blocks.ENTETE_CSS}{CSS}</style></head><body>\n'
        f'{site_blocks.entete_site("boat-diagram.html", LANGUES)}\n<div class="page">\n'
        '<h1>Boat diagrams</h1>'
        '<p class="chapo">The parts of the boats we sail, on the annotated plates of the course: '
        'from the X35 keelboat to the Ultim trimaran.</p>\n'
        f'<ul class="toc">{"".join(toc)}</ul>\n<main>\n{chr(10).join(sect)}\n</main></div>\n</body></html>\n')


def main() -> int:
    (SITE / "boat-diagram.html").write_text(page(), encoding="utf-8")
    print(f"{SITE / 'boat-diagram.html'} · {(SITE / 'boat-diagram.html').stat().st_size / 1024:.1f} Ko")
    return 0


if __name__ == "__main__":
    sys.exit(main())
