"""Tâche 82 : le groupe « Aile et planche » sur les copies figées /de/ /en/ /es/ /it/ /pt/stages.html.

Aucun générateur ne les réécrit (leur application date d'avant le questionnaire) : on y reporte les mêmes
changements que dans scripts/stages_page.py, et le ?v= des scripts est recalculé. Idempotent."""
import hashlib
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "projets/sailingmore/site"
LANGUES = ("de", "en", "es", "it", "pt")
NOMS = {"Planche à voile": "Aile et planche"}
LIBELLES = ["Aile et planche", "Wing and board", "Wing und Board", "Ala e tavola", "Ala y tabla", "Asa e prancha"]
CHAPOS = [
    ("Kite, wingfoil, planche à voile et pumpfoil : choisissez-les dans le filtre Support.",
     "Aile et planche (wing foil, kite ou planche à voile) et pumpfoil : choisissez-les dans le filtre Support."),
    ("Kite, wingfoil, windsurf and pumpfoil: pick them in the Board and boat filter.",
     "Wing and board (wing foil, kite or windsurf) and pumpfoil: pick them in the Type filter."),
    ("Kite, wingfoil, windsurf e pumpfoil: selezionali nel filtro Supporto.",
     "Ala e tavola (wing foil, kite o windsurf) e pumpfoil: selezionali nel filtro Tipo."),
    ("Kite, wingfoil, windsurf y pumpfoil: elíjalos en el filtro Soporte.",
     "Ala y tabla (wing foil, kite o windsurf) y pumpfoil: elíjalos en el filtro Tipo."),
    ("Kite, wingfoil, windsurf e pumpfoil: escolha-os no filtro Suporte.",
     "Asa e prancha (wing foil, kite ou windsurf) e pumpfoil: escolha-os no filtro Tipo."),
    ("Kite, Wingfoil, Windsurfen und Pumpfoil: im Filter Sportgerät wählen.",
     "Wing und Board (Wingfoil, Kite oder Windsurfen) und Pumpfoil: im Filter Art wählen."),
]
MOTIF_LIB = re.compile(r'(\\?)"fam_kite\\?": \\?"Kite\\?", \\?"fam_wingfoil\\?": \\?"Wingfoil\\?", \\?"fam_planche\\?": \\?"[^"\\]+\\?", ')
JS = [
    ("var FAM_ORDRE=['fam_croisiere','fam_deriveur','fam_kite','fam_wingfoil','fam_planche','fam_pumpfoil',",
     "var SUPPORTS_AILE=['fam_wingfoil','fam_kite','fam_planche'];\n"
     "var SUPPORT_ANCIEN=/^(fam_)?(aile|wing|wingfoil|kite|planche)$/;\n"
     "var FAM_ORDRE=['fam_croisiere','fam_deriveur','fam_aile','fam_pumpfoil',"),
    ("function famille(o){\n  if",
     "function famille(o){\n  var f=familleFine(o);return SUPPORTS_AILE.indexOf(f)<0?f:'fam_aile';\n}\nfunction familleFine(o){\n  if"),
    ("""return '<option value="'+f+'">'+esc(c(f))+'</option>'}).join('')}""",
     """return '<option value="'+(f==='fam_aile'?'aile':f)+'" data-f="'+f+'">'+esc(c(f))+'</option>'}).join('')}
  else if(fs){Array.prototype.forEach.call(fs.options,function(o){var f=o.getAttribute('data-f');o.textContent=f?c(f):t('tous')})}"""),
    ("if(sp&&famille(o)!==sp)return false;", "if(sp&&famille(o)!==(sp==='aile'?'fam_aile':sp))return false;"),
    ("    if(v==='tous')v='';\n", "    if(v==='tous')v='';\n    if(c[1]==='f-support'&&SUPPORT_ANCIEN.test(v))v='aile';\n"),
]
LIGNE = re.compile(r'<p class="pied" id="ecoles-(kite|wingfoil|planche)"><b data-c="fam_\1">[^<]*</b> : (.*?)</p>', re.S)
LIEN = re.compile(r'<a href="[^"]*">([^<]*)</a>')


def textes(s: str) -> str:
    it = iter(LIBELLES)
    if MOTIF_LIB.search(s):
        assert len(MOTIF_LIB.findall(s)) == 6, len(MOTIF_LIB.findall(s))
        s = MOTIF_LIB.sub(lambda m: f'{m[1]}"fam_aile{m[1]}": {m[1]}"{next(it)}{m[1]}", ', s)
    for a, b in CHAPOS:
        s = s.replace(a, b)
    return s


def ecoles(page: str) -> str:
    trouves = list(LIGNE.finditer(page))
    if not trouves:
        return page
    liens = {}
    for m in trouves:
        for a in LIEN.finditer(m[2]):
            liens[a[0]] = a[1].lower()
    ancres = "".join(f'<span id="ecoles-{m[1]}"></span>' for m in trouves)
    neuve = (f'<p class="pied" id="ecoles-aile">{ancres}<b data-c="fam_aile">Aile et planche</b> : '
             + " · ".join(sorted(liens, key=liens.get)) + "</p>")
    for m in reversed(trouves):
        page = page[:m.start()] + (neuve if m is trouves[0] else "") + page[m.end():]
    return page


for l in LANGUES:
    f = SITE / l / "stages.html"
    page = f.read_text(encoding="utf-8")
    scripts = re.findall(r'src="/(%s-stages[\w-]*\.js)\?v=\w+"' % l, page)
    assert scripts, l
    for nom in scripts:
        p = SITE / nom
        s = textes(p.read_text(encoding="utf-8"))
        if "FAM_ORDRE" in s and "SUPPORT_ANCIEN" not in s:
            for a, b in JS:
                assert s.count(a) == 1, (nom, a, s.count(a))
                s = s.replace(a, b)
        p.write_text(s, encoding="utf-8")
        v = hashlib.sha256(s.encode("utf-8")).hexdigest()[:8]
        page = re.sub(r'(src="/%s\?v=)\w+"' % re.escape(nom), lambda m: m[1] + v + '"', page)
    f.write_text(ecoles(textes(page)), encoding="utf-8")
    print(l, "ok", scripts)
