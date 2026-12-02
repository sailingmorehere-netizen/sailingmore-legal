from pathlib import Path
p = Path("scripts/cas_page.py")
s = p.read_text(encoding="utf-8")

# 1. états + frise, avant CSS
s = s.replace('CSS = """\nbody{background:#0a1a2b', '''ETATS = {
    "fr": ["↑ MONTE", "RESTE EN L'AIR", "↓ DESCEND"],
    "en": ["↑ GOES UP", "STAYS UP", "↓ COMES DOWN"],
    "de": ["↑ STEIGT", "BLEIBT OBEN", "↓ FÄLLT"],
    "it": ["↑ SALE", "RESTA ISSATA", "↓ SCENDE"],
    "es": ["↑ SUBE", "SIGUE IZADA", "↓ BAJA"],
    "pt": ["↑ SOBE", "FICA HASTEADA", "↓ DESCE"],
}
for _l, _e in ETATS.items():
    UI[_l]["etats"] = _e

# La frise : une ligne par minute. Chaque ligne cite le cas du JSON dont elle tire sa référence (aucune référence
# écrite ici) ; les pavillons portent leur état : 0 = monte, 1 = reste en l'air, 2 = descend.
FRISE = [("depart-avertissement-5-minutes", [("CLASSE", 0)]),
         ("depart-preparatoire-p", [("CLASSE", 1), ("P", 0)]),
         ("depart-retrait-du-preparatoire", [("CLASSE", 1), ("P", 2)]),
         ("depart-signal-de-depart", [("CLASSE", 2)])]
CLASSES_ETAT = ["up", "stay", "down"]

CSS = """
body{background:#0a1a2b''', 1)

# 2. CSS D5 (maquette d5-a) à la place de la peau sombre
debut = s.index('CSS = """')
fin = s.index('"""', debut + 10) + 3
css = r'''CSS = """
body{background:#f5f7fc;color:#0b1220;font-family:system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;line-height:1.55;margin:0;-webkit-font-smoothing:antialiased}
.cas-page{--bleu:#1c46ff;--encre:#0b1220;--gris:#475067;--trait:#dde2ee;max-width:50rem;margin:0 auto;padding:0 1.4rem 4rem}
.cas-page .chemin{color:#8a93ab;font-size:.72rem;letter-spacing:.04em;margin-top:2rem}
.cas-page .chemin a{color:inherit;text-decoration:none}
.cas-page h1{font-size:clamp(1.7rem,4vw,2.4rem);font-weight:800;letter-spacing:-.025em;margin:.45rem 0 .35rem}
.cas-page .chapo{color:var(--gris);max-width:40rem;margin:0 0 1.4rem}
.cas-page h2{font-size:.7rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--gris);margin:2.2rem 0 .8rem;scroll-margin-top:6rem}
.cas-page h2 span{color:#8a93ab;margin-left:.6rem;letter-spacing:.06em}
.et{display:inline-flex;align-items:center;gap:.3rem;font-size:.66rem;font-weight:800;letter-spacing:.05em;border-radius:999px;padding:.15rem .5rem;white-space:nowrap}
.et.up{background:#e8edff;color:#1c46ff}
.et.stay{background:#0b1220;color:#fff}
.et.down{background:#fff;color:#475067;border:1px solid var(--trait)}
.pav{display:inline-flex;align-items:center;justify-content:center;min-width:2rem;height:2rem;border-radius:6px;background:#fff;border:1.5px solid var(--encre);font-weight:800;font-size:.74rem;padding:0 .5rem;letter-spacing:-.02em}
.frise{margin:.6rem 0 0;padding:0;list-style:none}
.rang{position:relative;display:grid;grid-template-columns:3.6rem 1fr;gap:1.4rem;align-items:start;padding:.55rem 0 .9rem}
.rang .rail{position:absolute;left:5rem;top:1.9rem;bottom:-.6rem;width:2px;background:#c3cfee}
.rang:last-child .rail{display:none}
.min{font-variant-numeric:tabular-nums;font-weight:800;font-size:1rem;text-align:right;color:#8a93ab;padding-top:.35rem}
.rang.dep .min{color:var(--bleu)}
.bloc{position:relative;padding-left:1.5rem}
.dot{position:absolute;left:0;top:.62rem;width:.66rem;height:.66rem;border-radius:50%;background:#fff;border:2px solid #8fa0d8;transform:translateX(-50%) translateX(1px)}
.rang.dep .dot{background:var(--bleu);border-color:var(--bleu);box-shadow:0 0 0 4px #e8edff}
.l1{display:flex;align-items:center;gap:.5rem;flex-wrap:wrap}
.l1 .nomet{font-size:.98rem;margin-right:.2rem}
.l2{color:var(--gris);font-size:.9rem;margin-top:.15rem}
.l3{color:#8a93ab;font-size:.74rem;margin-top:.1rem}
.trio{display:flex;flex-wrap:wrap;gap:.5rem;margin:.9rem 0 0}
.cas-page .note{font-size:.78rem;color:#8a93ab;margin:.6rem 0 0}
.nav-moments{display:flex;flex-wrap:wrap;gap:.45rem;margin:1rem 0 0}
.nav-moments a{background:#fff;border:1px solid var(--trait);border-radius:999px;padding:.3rem .8rem;font-size:.78rem;color:var(--gris);text-decoration:none}
.nav-moments a:hover{border-color:var(--bleu);color:var(--bleu)}
.cas{display:grid;gap:.9rem;margin-top:1rem}
.carte{background:#fff;border:1px solid var(--trait);border-left:3px solid var(--bleu);border-radius:8px;padding:1rem 1.1rem}
.carte .titre{font-weight:800;font-size:1rem;margin:0 0 .55rem}
.ligne{display:grid;grid-template-columns:7.5rem 1fr;gap:.6rem;font-size:.9rem;padding:.28rem 0}
.ligne em{font-style:normal;color:var(--gris);font-size:.74rem;letter-spacing:.1em;text-transform:uppercase;padding-top:.18rem}
.ref{font-size:.74rem;color:#8a93ab;margin-top:.6rem}
.mini{display:inline-flex;gap:.3rem;margin-left:.5rem;vertical-align:middle}
.mini b{background:#e8edff;color:var(--bleu);border-radius:4px;padding:0 .4rem;font-size:.68rem;font-weight:800;letter-spacing:.04em}
.preps{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.8rem}
.preps div{background:#fff;border:1px solid var(--trait);border-radius:8px;padding:.45rem .65rem;font-size:.78rem}
.preps b{font-weight:800;margin-right:.35rem}
.preps i{font-style:normal;color:var(--gris)}
.pied{color:#8a93ab;font-size:.75rem;margin-top:3rem;border-top:1px solid var(--trait);padding-top:1rem}
.pied a{color:var(--bleu)}
@media(max-width:44rem){.ligne{grid-template-columns:1fr}.rang{gap:.8rem}.rang .rail{left:3.6rem}}
"""'''
s = s[:debut] + css + s[fin:]

# 3. JS : frise
ancien = """    document.getElementById('seq').innerHTML = u.etapes.map(function(e, i){
      return '<div class="etape' + (i === 3 ? ' dep' : '') + '"><div class="heure">' + esc(e[0]) + '</div><b>' + esc(e[1]) + '</b><span>' + esc(e[2]) + '</span></div>'; }).join('');"""
nouveau = """    document.getElementById('seq').innerHTML = data.frise.map(function(r, i){
      var e = u.etapes[i], c = CAS.filter(function(x){ return x.id === r.cas; })[0];
      return '<li class="rang' + (i === 3 ? ' dep' : '') + '"><span class="rail"></span><div class="min">' + esc(e[0]) + '</div><div class="bloc"><span class="dot"></span>'
        + '<div class="l1"><b class="nomet">' + esc(e[1]) + '</b>' + r.pav.map(function(q){
            return '<span class="pav">' + esc(nomPav(q[0], l)) + '</span><span class="et ' + CE[q[1]] + '">' + esc(u.etats[q[1]]) + '</span>'; }).join('')
        + '</div><div class="l2">' + esc(e[2]) + '</div><div class="l3">' + esc(u.ref) + ' — ' + esc(reference(c, l)) + '</div></div></li>'; }).join('');
    document.getElementById('etats').innerHTML = [0, 1, 2].map(function(k){ return '<span class="et ' + CE[k] + '">' + esc(u.etats[k]) + '</span>'; }).join('');"""
assert ancien in s
s = s.replace(ancien, nouveau)
assert "CAS = data.cas, ORDRE = data.ordre;" in s
s = s.replace("CAS = data.cas, ORDRE = data.ordre;", "CAS = data.cas, ORDRE = data.ordre, CE = ['up', 'stay', 'down'];")

# 4. vérification
s = s.replace('    if len(d["cas"]) < 60:', '''    ids = {c["id"] for c in d["cas"]}
    for cid, _ in FRISE:
        if cid not in ids:
            pb.append(f"frise : cas {cid} absent du JSON")
    if len(d["cas"]) < 60:''')

# 5. données
a = '"pavillons": d["pavillons"], "cas": d["cas"], "ordre": MOMENTS}'
assert a in s
s = s.replace(a, '''"pavillons": d["pavillons"], "cas": d["cas"], "ordre": MOMENTS,
                "frise": [{"cas": cid, "pav": [list(q) for q in pv]} for cid, pv in FRISE]}''')

# 6. HTML frise
ancien = '''    etapes = "".join(f'<div class="etape{" dep" if i == 3 else ""}"><div class="heure">{e(a)}</div><b>{e(b)}</b>'
                     f'<span>{e(c)}</span></div>' for i, (a, b, c) in enumerate(u["etapes"]))
'''
assert ancien in s
s = s.replace(ancien, '''    par_id = {c["id"]: c for c in d["cas"]}
    etapes = ""
    for i, ((a, b, c), (cid, pv)) in enumerate(zip(u["etapes"], FRISE)):
        puces = "".join(f'<span class="pav">{e(d["pavillons"].get(q, {}).get("fr", q))}</span>'
                        f'<span class="et {CLASSES_ETAT[k]}">{e(u["etats"][k])}</span>' for q, k in pv)
        etapes += (f'<li class="rang{" dep" if i == 3 else ""}"><span class="rail"></span><div class="min">{e(a)}</div>'
                   f'<div class="bloc"><span class="dot"></span><div class="l1"><b class="nomet">{e(b)}</b>{puces}</div>'
                   f'<div class="l2">{e(c)}</div><div class="l3">{e(u["ref"])} — {e(_ref_fr(par_id[cid]))}</div></div></li>')
    etats = "".join(f'<span class="et {CLASSES_ETAT[k]}">{e(u["etats"][k])}</span>' for k in range(3))
''')
a = '''<div class="seq" id="seq">{etapes}</div>\''''
assert a in s
s = s.replace(a, '''<ol class="frise" id="seq">{etapes}</ol>\'
        f'<div class="trio" id="etats">{etats}</div>\'''')
assert '<div class="pav" id="pav">' in s
s = s.replace('<div class="pav" id="pav">', '<div class="preps" id="pav">')
p.write_text(s, encoding="utf-8")
print("ok")
