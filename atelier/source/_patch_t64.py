"""Repli tâche 64 : pavillons_cours.py est introuvable (relais circulaire), cours_page.py ne se
reconstruit donc pas. Mêmes remplacements que dans cours_page.py, appliqués au HTML de la copie."""
from pathlib import Path

R = [
 ("promptement une pénalité d'un tour (un virement et un empannage) après s'être écarté des autres ; en cas",
  "promptement une pénalité de deux tours (chaque tour comprend un virement et un empannage) après s'être écarté des autres ; un seul tour suffit pour la règle 31 ; en cas"),
 ("une <a href=\"lexique.html#penalite\">pénalité</a> d'un <a href=\"lexique.html#tour-de-penalite\">tour</a>.",
  "une <a href=\"lexique.html#penalite\">pénalité</a> de deux <a href=\"lexique.html#tour-de-penalite\">tours</a> (un seul pour la règle 31)."),
 ("promptly taking a One-Turn Penalty (one tack and one gybe) after clearing other boats; if",
  "promptly taking a Two-Turns Penalty (each turn includes one tack and one gybe) after clearing other boats; one turn is enough for rule 31; if"),
 ("she takes a one-turn <a href=\"lexique.html#penalite\">penalty</a> (<a href=\"lexique.html#tour-de-penalite\">turn</a>).",
  "she takes a two-turns <a href=\"lexique.html#penalite\">penalty</a> (<a href=\"lexique.html#tour-de-penalite\">turns</a>; only one for rule 31)."),
 ("penalità di un giro (una virata e un'abbattuta) dopo", "penalità di due giri (ogni giro comprende una virata e un'abbattuta) dopo"),
 ("vantaggio significativo la penalità è il ritiro.", "vantaggio significativo la penalità è il ritiro; per la regola 31 basta un giro."),
 ("penalità</a> di un <a href=\"lexique.html#tour-de-penalite\">giro</a>.", "penalità</a> di due <a href=\"lexique.html#tour-de-penalite\">giri</a> (uno solo per la regola 31)."),
 ("penalización de un giro (una virada y una trasluchada) tras separarse de los demás; si causó",
  "penalización de dos giros (cada giro incluye una virada y una trasluchada) tras separarse de los demás; basta un giro para la regla 31; si causó"),
 ("penalización</a> de un <a href=\"lexique.html#tour-de-penalite\">giro</a>.", "penalización</a> de dos <a href=\"lexique.html#tour-de-penalite\">giros</a> (uno solo para la regla 31)."),
 ("penalização de uma volta (uma viragem e uma cambada) depois de se afastar dos outros; se causou",
  "penalização de duas voltas (cada volta inclui uma viragem e uma cambada) depois de se afastar dos outros; basta uma volta para a regra 31; se causou"),
 ("penalização</a> de uma <a href=\"lexique.html#tour-de-penalite\">volta</a>.", "penalização</a> de duas <a href=\"lexique.html#tour-de-penalite\">voltas</a> (só uma para a regra 31)."),
 ("umgehend eine Ein-Drehung-Strafe (eine Wende und eine Halse) ausführt; bei schwerem",
  "umgehend eine Zwei-Drehungen-Strafe (jede Drehung umfasst eine Wende und eine Halse) ausführt; für Regel 31 genügt eine Drehung; bei schwerem"),
 ("Strafe</a> von einer <a href=\"lexique.html#tour-de-penalite\">Drehung</a> aus.", "Strafe</a> von zwei <a href=\"lexique.html#tour-de-penalite\">Drehungen</a> aus (nur eine bei Regel 31)."),
]
site = Path("projets/sailingmore/site")
for f in sorted(site.glob("*cours*regate-marques-obstacles-et-penalites*.html")):
    t = f.read_text(encoding="utf-8")
    n = 0
    for a, b in R:
        if a in t:
            t = t.replace(a, b)
            n += 1
    f.write_text(t, encoding="utf-8")
    print(f.name, n)
