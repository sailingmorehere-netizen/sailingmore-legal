"""Tâche 85 : bascule les pages de ports, après avoir vérifié page par page que le fond ne bouge pas.

    python3 scripts/_d5ports_bascule.py            # à blanc : contrôle seul
    python3 scripts/_d5ports_bascule.py --ecrire   # contrôle puis écrit (rien si une seule page diffère)
"""
import collections
import html as H
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import peau_d5_ports as D5  # noqa: E402
import ports_i18n  # noqa: E402

SITE = D5.tete_page.SITE
V = D5.tete_page.peau().VALEURS
TEMOINS = ["fra", "ita", "hrv", "grc", "esp", "nld", "swe", "gbr", "usa", "nor"]
PAYS_SLUG = ["-france-", "-italie-", "-croatie-", "-grece-", "-espagne-", "-pays-bas-", "-suede-", "-royaume-uni-",
             "-etats-unis-", "-norvege-"]


def couleurs(s):
    """Les trois remplacements de couleur voulus dans les scripts de carte."""
    for a, nom in (("#e23a3e", "bleu"), ("#0a1a2b", "encre"), ("#9db2c6", "etiquette")):
        s = re.sub(a, V[nom], s, flags=re.I)
    return s


def fond(t, rel):
    """Tout ce qui ne doit pas changer : <head> de référencement, données, scripts, tableaux, texte."""
    scripts = [couleurs(x) for x in re.findall(r"<script\b[^>]*>.*?</script>", t, re.S)
               if "a.courriel[data-a][data-b]" not in x]
    r = {
        "titre": re.findall(r"<title>.*?</title>", t, re.S),
        "meta": re.findall(r'<meta (?:name="(?:description|robots|google-site-verification)"|property="og:)[^>]*>', t),
        "liens": re.findall(r'<link rel="(?:canonical|alternate)"[^>]*>', t),
        "scripts": scripts,
        "tableaux": re.findall(r"<table\b.*?</table>", t, re.S) if rel != "ports.html" else
        re.findall(r"<tbody>.*?</tbody>", t, re.S),
        "h1": re.findall(r"<h1[^>]*>.*?</h1>", t, re.S),
        "avis": re.findall(r'<p class="avis-construction".*?</p>', t, re.S),
    }
    m = re.search(r"<main>.*?</main>", t, re.S)
    if m:
        c = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", "", m[0], flags=re.S)
        r["texte"] = " ".join(H.unescape(re.sub(r"<[^>]+>", " ", c)).split())
        r["adresses"] = [couleurs(a) for a in re.findall(r'(?:href|src)="([^"]*)"', c)
                         if not a.startswith(("mailto:", "/contact.html"))]
    return r


def main():
    ecrire = "--ecrire" in sys.argv
    vues = D5.pages(SITE)
    ecarts, prets, courriels = [], [], 0
    poids_avant = poids_apres = 0
    temoins = {}
    for f in vues:
        rel = f.relative_to(SITE).as_posix()
        avant = f.read_text(encoding="utf-8")
        apres = D5.habiller(avant, rel)
        a, b = fond(avant, rel), fond(apres, rel)
        for cle in a:
            if a[cle] != b[cle]:
                ecarts.append((rel, cle))
        if D5.habiller(apres, rel) != apres:
            ecarts.append((rel, "non idempotent"))
        courriels += bool(D5._VIEUX_COURRIEL.search(avant))
        poids_avant += len(avant.encode())
        poids_apres += len(apres.encode())
        prets.append((f, avant, apres))
        for s in PAYS_SLUG:
            if s in rel and s not in temoins and "<h2>Autour du port</h2>" in avant:
                temoins[s] = (rel, a, b)
    print(f"pages {len(vues)} ; écarts de fond {len(ecarts)} ; adresses en clair remplacées {courriels}")
    for k, n in collections.Counter(c for _, c in ecarts).items():
        print("  ", k, n, [r for r, c in ecarts if c == k][:3])
    print(f"poids HTML : {poids_avant / 1e6:.0f} Mo -> {poids_apres / 1e6:.0f} Mo")
    print("dix fiches témoins (pays différents) :")
    for rel, a, b in temoins.values():
        coords = re.findall(r'"latitude": ?([\d.-]+), ?"longitude": ?([\d.-]+)', " ".join(b["scripts"]))
        print(f"   {rel} : coordonnées {coords[0] if coords else '?'} ; tableaux {len(b['tableaux'])} identiques "
              f"{a['tableaux'] == b['tableaux']} ; texte identique {a['texte'] == b['texte']} ; "
              f"scripts identiques {a['scripts'] == b['scripts']} ; « marée » dans le texte {'marée' in b['texte'].lower()}")
    if ecarts:
        return 1
    if ecrire:
        n = 0
        for f, avant, apres in prets:
            if apres != avant:
                f.write_text(apres, encoding="utf-8")
                n += 1
        (SITE / "ports" / "fiches.css").write_text(D5.feuille(), encoding="utf-8")
        print(f"écrites : {n} ; ports/fiches.css : {len(D5.feuille().encode())} octets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
