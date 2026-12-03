"""Tâche 88 — contrôles de la copie : pages écrites, six langues, clic sur « Rejouer la séquence » (maquette DOM minimale sous node)."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
SITE = ICI / "projets/sailingmore/site"
sys.path.insert(0, str(ICI / "scripts"))
import cours_page  # noqa: E402

ok = True


def verdict(nom, cond, detail=""):
    global ok
    ok = ok and bool(cond)
    print(("OK    " if cond else "ÉCHEC ") + nom + (" — " + detail if detail else ""))


# 1. page bibliothèque
h = (SITE / "library/race-situations/index.html").read_text(encoding="utf-8")
lignes = re.sub(r"<script\b.*?</script>", "", h, flags=re.S).count('<li class="rang')  # le gabarit JS ne compte pas
verdict("frise : 4 lignes", lignes == 4, str(lignes))
verdict("frise : minutes 5:00 4:00 1:00 0:00", all(f'<div class="min">{m}</div>' in h for m in ("5:00", "4:00", "1:00", "0:00")))
verdict("badges d'état", all(x in h for x in ("↑ MONTE", "RESTE EN L'AIR", "↓ DESCEND")))
verdict("références de la frise (Règle 26)", h.count("Référence — Règle 26") >= 4)
verdict("cartes de cas", h.count('class="carte"') >= 60, str(h.count('class="carte"')))
verdict("préparatoires", 'class="preps"' in h and "<b>Noir</b>" in h)
verdict("bandeau en construction", "construction" in h.lower())
verdict("barre du site", '<header class="entete">' in h)
verdict("aucun script d'horloge (A est statique)", "setInterval" not in h and "Date.now" not in h and "hcours" not in h)
verdict("six langues dans la page", all(f'"{l}":' in h for l in ("fr", "en", "de", "it", "es", "pt")) and h.count("RESTA ISSATA") == 1)

# 2. chapitre du cours dans les six langues
suf = {"fr": "", "en": "-en", "de": "-de", "it": "-it", "es": "-es", "pt": "-pt"}
for l, s in suf.items():
    p = SITE / f"cours-regate-le-depart-et-le-parcours{s}.html"
    c = p.read_text(encoding="utf-8")
    bloc = re.search(r'<div class="hcours".*?</ol>', c, re.S)
    reps = all(f"<b>{m}</b>" in bloc.group(0) for m in ("5:00", "4:00", "1:00", "0:00")) if bloc else False
    verdict(f"cours {l} : horloge + 4 repères lisibles sans script", bloc is not None and reps and 'class="grand">5:00<' in c)
    verdict(f"cours {l} : bouton + script", "rejouer" in c and "querySelectorAll('.hcours')" in c)
    verdict(f"cours {l} : texte du chapitre intact", "faux" in c.lower() or "Fehlstart" in c or "recall" in c.lower() or "salida nula" in c.lower() or "falsa" in c.lower() or "falsa" in c.lower() or "partenza" in c.lower() or "start" in c.lower())

# 3. clic : 0:00 -> 5:00 -> 4:00 -> 1:00 -> 0:00
js = cours_page.JS_HORLOGE
test = r"""
var timers = [], now = 0;
global.setTimeout = function(f, ms){ timers.push({f: f, t: now + ms}); return timers.length; };
global.clearTimeout = function(){ timers.length = 0; };
function el(){ return {textContent:'', hidden:true, attrs:{}, style:{vals:{}, setProperty:function(k,v){this.vals[k]=v;}},
  setAttribute:function(k,v){this.attrs[k]=v;}, getAttribute:function(k){return this.attrs[k];}, listeners:{},
  addEventListener:function(e,f){this.listeners[e]=f;}}; }
var gr = el(), nom = el(), cad = el(), btn = el(), h = el();
gr.textContent = '5:00';
h.attrs['data-noms'] = JSON.stringify(['A','B','C','D']);
h.querySelector = function(s){ return {'.cadran':cad,'.grand':gr,'.petit2':nom,'.rejouer':btn}[s]; };
global.document = { querySelectorAll: function(){ return [h]; } };
""" + js + r"""
var vu = [];
function etat(){ return gr.textContent + '@' + cad.style.vals['--a']; }
vu.push('figé:' + etat() + ' bouton visible:' + (btn.hidden === false));
function avance(){ var n = 0; while(timers.length){ var t = timers.shift(); t.f(); vu.push(etat()); n++; } return n; }
btn.listeners.click(); vu.push('clic:' + etat());
avance();
// deuxième clic depuis 0:00
btn.listeners.click(); vu.push('re-clic depuis 0:00:' + etat());
avance();
console.log(JSON.stringify(vu));
"""
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / "t.js"
    f.write_text(test, encoding="utf-8")
    r = subprocess.run(["node", str(f)], capture_output=True, text=True, cwd=d)
print(r.stdout, r.stderr[:300])
vu = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else []
attendu = ["figé:5:00@undefined bouton visible:true", "clic:5:00@0deg", "4:00@72deg", "1:00@288deg", "0:00@360deg",
           "re-clic depuis 0:00:5:00@0deg", "4:00@72deg", "1:00@288deg", "0:00@360deg"]
verdict("clic : 5:00 → 4:00 → 1:00 → 0:00, arrêt à 0:00, rejouable depuis 0:00", vu == attendu, str(vu))
print("TOUT OK" if ok else "DES ÉCHECS")
