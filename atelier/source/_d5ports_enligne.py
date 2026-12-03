"""Lecture seule : ce que porte la version en ligne de trois pages de ports."""
import urllib.request
for u in ("ports.html", "ports/escale.html", "ports/aci-marina-dubrovnik-croatie-5042.html"):
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://sailingmore.fr/" + u, headers={"User-Agent": "controle/1.0"}), timeout=30)
        t = r.read().decode("utf-8", "replace")
    except Exception as e:
        print(u, e)
        continue
    print(u, r.status, len(t))
    for m in ("avis-debut", "pl-debut", "entete-debut", 'class="entete"', "cr-debut", "mer-debut", 'id="equilibre"', "gsc-debut",
              "ports-statique-debut", "avis-construction", 'data-peau="d5"'):
        print("   ", m, t.count(m))
