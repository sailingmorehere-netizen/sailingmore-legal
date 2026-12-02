from pathlib import Path
p = Path("scripts/cours_page.py")
s = p.read_text(encoding="utf-8")

bloc = r'''# ── L'HORLOGE DU DÉPART (tâche 88, forme D validée par Nicolas le 02/12/2026) ───────────────────────────────────
# Peau D5 de la maquette d5-d (ivoire, bleu #1c46ff, panneau blanc, titres 800). C'est une DÉMONSTRATION : une horloge
# vivante afficherait 0:00 pour toujours dans un cours. Le cadran reste donc figé sur 5:00 ; le bouton « Rejouer la
# séquence » (créé affiché par le script, caché sans lui) le remet à 5:00 puis l'avance repère par repère
# (5:00 → 4:00 → 1:00 → 0:00) et s'arrête à 0:00. Sans JavaScript : cadran à 5:00 et les quatre repères écrits en liste.
HORLOGE = {
    "fr": {"t": "Les cinq minutes, à l'horloge", "dans": "départ dans", "bouton": "Rejouer la séquence",
           "legende": "Le bleu, c'est le temps déjà passé ; la ligne blanche, c'est maintenant ; la dernière minute est en gris plus soutenu.",
           "demo": "Démonstration : le cadran ne tourne pas seul. Il attend sur 5:00 ; le bouton l'avance repère par repère jusqu'à 0:00.",
           "aria": "Cadran du départ, figé sur 5:00"},
    "en": {"t": "The five minutes, on the clock", "dans": "start in", "bouton": "Replay the sequence",
           "legende": "Blue is the time already gone; the white line is now; the last minute is the darker grey.",
           "demo": "Demonstration: the dial does not run by itself. It waits at 5:00; the button moves it on mark by mark to 0:00.",
           "aria": "Start dial, fixed at 5:00"},
    "de": {"t": "Die fünf Minuten auf der Uhr", "dans": "Start in", "bouton": "Ablauf wiederholen",
           "legende": "Blau ist die schon verstrichene Zeit; die weiße Linie ist jetzt; die letzte Minute ist das dunklere Grau.",
           "demo": "Vorführung: Die Uhr läuft nicht von selbst. Sie wartet bei 5:00; die Taste rückt sie Marke für Marke bis 0:00 vor.",
           "aria": "Startuhr, fest auf 5:00"},
    "it": {"t": "I cinque minuti, sull'orologio", "dans": "partenza tra", "bouton": "Riproduci la sequenza",
           "legende": "L'azzurro è il tempo già passato; la linea bianca è adesso; l'ultimo minuto è il grigio più scuro.",
           "demo": "Dimostrazione: il quadrante non gira da solo. Aspetta su 5:00; il pulsante lo fa avanzare segno per segno fino a 0:00.",
           "aria": "Quadrante della partenza, fermo su 5:00"},
    "es": {"t": "Los cinco minutos, en el reloj", "dans": "salida en", "bouton": "Repetir la secuencia",
           "legende": "El azul es el tiempo ya pasado; la línea blanca es ahora; el último minuto es el gris más intenso.",
           "demo": "Demostración: la esfera no gira sola. Espera en 5:00; el botón la hace avanzar marca por marca hasta 0:00.",
           "aria": "Esfera de la salida, fija en 5:00"},
    "pt": {"t": "Os cinco minutos, no relógio", "dans": "partida em", "bouton": "Repetir a sequência",
           "legende": "O azul é o tempo já passado; a linha branca é agora; o último minuto é o cinzento mais escuro.",
           "demo": "Demonstração: o mostrador não gira sozinho. Espera em 5:00; o botão avança-o marca a marca até 0:00.",
           "aria": "Mostrador da partida, parado em 5:00"},
}

CSS_HORLOGE = """
@property --a{syntax:'<angle>';inherits:true;initial-value:0deg}
.hcours{--bleu:#1c46ff;--encre:#0b1220;--gris:#475067;--trait:#dde2ee;background:#fff;color:var(--encre);border:1px solid var(--trait);border-radius:10px;padding:1.2rem 1.4rem 1.4rem;margin:1.4rem 0}
.hcours h3{font-size:1.05rem;font-weight:800;letter-spacing:-.01em;margin:0 0 1.6rem;color:var(--encre);text-transform:none}
.hcours .hwrap{display:flex;flex-wrap:wrap;gap:3rem;align-items:center;padding:0 2.5rem}
.hcours .cadran{--a:0deg;position:relative;flex:none;width:min(17rem,64vw);aspect-ratio:1;border-radius:50%;
  background:conic-gradient(from 0deg,#1c46ff 0 var(--a),#dfe6ff var(--a) 288deg,#c9d4ff 288deg 360deg);
  transition:--a .9s ease-in-out}
.hcours .rep{position:absolute;inset:-2.2rem;display:flex;justify-content:center;align-items:flex-start;pointer-events:none}
.hcours .rep>span{font-size:.74rem;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--encre)}
.hcours .marque{position:absolute;inset:0;transform:rotate(var(--a))}
.hcours .marque::before{content:"";position:absolute;left:50%;top:0;width:5px;height:3rem;background:#fff;transform:translateX(-50%);box-shadow:0 0 0 1px rgba(11,18,32,.12)}
.hcours .centre{position:absolute;inset:3rem;background:#fff;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.25rem;box-shadow:0 2px 18px rgba(11,18,32,.08);text-align:center}
.hcours .grand{font-size:2.3rem;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-.03em;line-height:1}
.hcours .petit,.hcours .petit2{font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;color:#8a93ab}
.hcours .petit2{color:var(--bleu);font-weight:800}
.hcours .droite{flex:1 1 15rem;min-width:0}
.hcours .reperes{list-style:none;margin:0;padding:0}
.hcours .reperes li{display:grid;grid-template-columns:3rem 1fr;gap:.7rem;padding:.5rem 0;border-bottom:1px solid var(--trait);font-size:.9rem;color:var(--gris)}
.hcours .reperes li:last-child{border-bottom:0}
.hcours .reperes b{font-variant-numeric:tabular-nums;font-weight:800;color:var(--encre)}
.hcours .reperes li:last-child b{color:var(--bleu)}
.hcours .reperes i{font-style:normal;font-weight:800;color:var(--encre)}
.hcours .legende,.hcours .demo{font-size:.8rem;color:#6d7794;margin:.8rem 0 0}
.hcours .rejouer{margin-top:.9rem;background:var(--bleu);color:#fff;border:0;border-radius:999px;padding:.55rem 1.1rem;font:inherit;font-size:.84rem;font-weight:800;cursor:pointer}
.hcours .rejouer:focus-visible{outline:3px solid #9db4ff;outline-offset:2px}
@media(prefers-reduced-motion:reduce){.hcours .cadran{transition:none}}
@media(max-width:34rem){.hcours .hwrap{padding:0 1.6rem;gap:2.4rem}}
"""

JS_HORLOGE = r"""
(function(){
  var T = [300, 240, 60, 0], PAS = 1400;
  Array.prototype.forEach.call(document.querySelectorAll('.hcours'), function(h){
    var cad = h.querySelector('.cadran'), gr = h.querySelector('.grand'), nom = h.querySelector('.petit2'),
        btn = h.querySelector('.rejouer'), noms = JSON.parse(h.getAttribute('data-noms')), tm = null;
    function aff(i){
      var t = T[i];
      gr.textContent = Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2);
      cad.style.setProperty('--a', (360 * (300 - t) / 300) + 'deg');
      nom.textContent = noms[i];
      h.setAttribute('data-etape', i);
    }
    function rejouer(){
      clearTimeout(tm);
      aff(0);
      var i = 0;
      (function suite(){ tm = setTimeout(function(){ i++; aff(i); if(i < 3) suite(); }, PAS); })();
    }
    btn.hidden = false;
    btn.addEventListener('click', rejouer);
  });
})();
"""


def _horloge(lang: str) -> str:
    import cas_page  # noqa: PLC0415  (les noms des quatre repères : une seule source, la page des cas de régate)
    h = HORLOGE[lang]
    et = cas_page.UI[lang]["etapes"]
    reps = "".join(f'<div class="rep" style="transform:rotate({a}deg)"><span style="transform:rotate({-a}deg)">{m}</span></div>'
                   for m, a in (("5:00", -13), ("4:00", 72), ("1:00", 288), ("0:00", 13)))
    liste = "".join(f"<li><b>{_e(m)}</b><span><i>{_e(n)}</i> — {_e(d)}</span></li>" for m, n, d in et)
    noms = _html.escape(json.dumps([n for _, n, _ in et], ensure_ascii=False), quote=True)
    return (f'<div class="hcours" id="horloge-{lang}" data-noms="{noms}"><h3>{_e(h["t"])}</h3>'
            f'<div class="hwrap"><div class="cadran" role="img" aria-label="{_e(h["aria"])}">{reps}<div class="marque"></div>'
            f'<div class="centre"><span class="petit">{_e(h["dans"])}</span><div class="grand">5:00</div>'
            f'<span class="petit2">{_e(et[0][1])}</span></div></div>'
            f'<div class="droite"><ol class="reperes">{liste}</ol><p class="legende">{_e(h["legende"])}</p>'
            f'<p class="demo">{_e(h["demo"])}</p>'
            f'<button type="button" class="rejouer" hidden>{_e(h["bouton"])}</button></div></div></div>')


'''
marque = "def _chapitre(n: int, ch: dict, lang: str) -> str:"
assert marque in s
s = s.replace(marque, bloc + marque, 1)

a = "    schemas = _schemas(ch[\"schemas\"], lang) if ch[\"schemas\"] else \"\"\n"
assert a in s
s = s.replace("    regles = \"\"\n    if ch[\"regles\"]:", "    horloge = _horloge(lang) if ch[\"id\"] == \"depart\" else \"\"\n    regles = \"\"\n    if ch[\"regles\"]:", 1)
b = "f'{corps}{pav}{regles}{schemas}{simu}{exo}"
assert b in s
s = s.replace(b, "f'{corps}{horloge}{pav}{regles}{schemas}{simu}{exo}", 1)

c = "{CSS_ENTREE}{pavillons_cours.CSS}{_css_schemas()}</style>"
assert c in s
s = s.replace(c, "{CSS_ENTREE}{pavillons_cours.CSS}{_css_schemas()}{CSS_HORLOGE}</style>", 1)
d = "f'<script>{JS.replace(\"__LANGUES__\", json.dumps(LANGUES))}</script>\\n</body></html>\\n')"
assert d in s
s = s.replace(d, "f'<script>{JS.replace(\"__LANGUES__\", json.dumps(LANGUES))}</script>\\n<script>{JS_HORLOGE}</script>\\n</body></html>\\n')", 1)
p.write_text(s, encoding="utf-8")
print("ok")
