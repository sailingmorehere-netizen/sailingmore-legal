"""Tâche 82 : un seul support « Aile et planche » (wingfoil + kite + planche) dans scripts/stages_page.py.
Idempotent. Rouvrir les trois : remettre les trois clés et vider SUPPORTS_AILE."""
import re
from pathlib import Path

F = Path(__file__).resolve().parent / "stages_page.py"
s = F.read_text(encoding="utf-8")
if "fam_aile" in s:
    raise SystemExit("déjà appliqué")


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a))
    s = s.replace(a, b)


r('ORDRE_FAMILLES = ("fam_croisiere", "fam_deriveur", "fam_kite", "fam_wingfoil", "fam_planche", "fam_pumpfoil",',
  '# Aile et planche (tâche 82) : wingfoil, kite et planche à voile ne font qu\'un support tant que l\'offre est\n'
  '# mince. Les trois disciplines restent dans la base ; pour rouvrir les trois, vider SUPPORTS_AILE (et son\n'
  '# jumeau JavaScript) et remettre les trois clés dans ORDRE_FAMILLES et FAM_ORDRE.\n'
  'SUPPORTS_AILE = ("fam_wingfoil", "fam_kite", "fam_planche")\n'
  'ORDRE_FAMILLES = ("fam_croisiere", "fam_deriveur", "fam_aile", "fam_pumpfoil",')

r('''def _famille(o: dict) -> str:
    if''', '''def _famille(o: dict) -> str:
    cle = _famille_fine(o)
    return "fam_aile" if cle in SUPPORTS_AILE else cle


def _famille_fine(o: dict) -> str:
    if''')

# Ligne « écoles » : une seule pour le groupe ; les anciennes ancres #ecoles-kite… restent.
r('for d in ("kite", "wingfoil", "planche", "pumpfoil"):', 'for d in ("aile", "pumpfoil"):')
r('if _famille(o) == "fam_" + d and o.get("discipline"):', 'if _famille(o) == "fam_" + d and o.get("discipline"):')
r('''            lignes.append(f'<p class="pied" id="ecoles-{d}"><b data-c="fam_{d}">\'''',
  '''            ancres = "".join(f'<span id="ecoles-{a[4:]}"></span>' for a in SUPPORTS_AILE) if d == "aile" else ""
            lignes.append(f'<p class="pied" id="ecoles-{d}">{ancres}<b data-c="fam_{d}">\'''')

r("var FAM_ORDRE=['fam_croisiere','fam_deriveur','fam_kite','fam_wingfoil','fam_planche','fam_pumpfoil',",
  "var SUPPORTS_AILE=['fam_wingfoil','fam_kite','fam_planche'];\n"
  "/* Anciennes valeurs de ?support= : elles filtrent le groupe, et l'adresse se réécrit en support=aile. */\n"
  "var SUPPORT_ANCIEN=/^(fam_)?(aile|wing|wingfoil|kite|planche)$/;\n"
  "var FAM_ORDRE=['fam_croisiere','fam_deriveur','fam_aile','fam_pumpfoil',")
r("function famille(o){\n  if", "function famille(o){\n  var f=familleFine(o);return SUPPORTS_AILE.indexOf(f)<0?f:'fam_aile';\n}\nfunction familleFine(o){\n  if")

r("""return '<option value="'+f+'">'+esc(c(f))+'</option>'}).join('')}""",
  """return '<option value="'+(f==='fam_aile'?'aile':f)+'" data-f="'+f+'">'+esc(c(f))+'</option>'}).join('')}
  else if(fs){Array.prototype.forEach.call(fs.options,function(o){var f=o.getAttribute('data-f');o.textContent=f?c(f):t('tous')})}""")
r("if(sp&&famille(o)!==sp)return false;", "if(sp&&famille(o)!==(sp==='aile'?'fam_aile':sp))return false;")
r("    if(v==='tous')v='';\n", "    if(v==='tous')v='';\n    if(c[1]==='f-support'&&SUPPORT_ANCIEN.test(v))v='aile';\n")

# Libellé, dans les six langues servies (pas de polonais).
LIB = {"Kite\", \"fam_wingfoil\": \"Wingfoil\", \"fam_planche\": \"Planche à voile": "Aile et planche",
       }
noms = ["Aile et planche", "Wing and board", "Wing und Board", "Ala e tavola", "Ala y tabla", "Asa e prancha"]
motif = re.compile(r'"fam_kite": "Kite", "fam_wingfoil": "Wingfoil", "fam_planche": "[^"]+", ')
assert len(motif.findall(s)) == 6
it = iter(noms)
s = motif.sub(lambda m: f'"fam_aile": "{next(it)}", ', s)

# Chapô.
r("Kite, wingfoil, planche à voile et pumpfoil : choisissez-les dans le filtre Support.",
  "Aile et planche (wing foil, kite ou planche à voile) et pumpfoil : choisissez-les dans le filtre Support.")
r("Kite, wingfoil, windsurf and pumpfoil: pick them in the Board and boat filter.",
  "Wing and board (wing foil, kite or windsurf) and pumpfoil: pick them in the Type filter.")
r("Kite, wingfoil, windsurf e pumpfoil: selezionali nel filtro Supporto.",
  "Ala e tavola (wing foil, kite o windsurf) e pumpfoil: selezionali nel filtro Tipo.")
r("Kite, wingfoil, windsurf y pumpfoil: elíjalos en el filtro Soporte.",
  "Ala y tabla (wing foil, kite o windsurf) y pumpfoil: elíjalos en el filtro Tipo.")
r("Kite, wingfoil, windsurf e pumpfoil: escolha-os no filtro Suporte.",
  "Asa e prancha (wing foil, kite ou windsurf) e pumpfoil: escolha-os no filtro Tipo.")
r("Kite, Wingfoil, Windsurfen und Pumpfoil: im Filter Sportgerät wählen.",
  "Wing und Board (Wingfoil, Kite oder Windsurfen) und Pumpfoil: im Filter Art wählen.")
F.write_text(s, encoding="utf-8")
print("appliqué")
