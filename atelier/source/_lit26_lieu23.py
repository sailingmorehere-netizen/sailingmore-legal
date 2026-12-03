"""Tâche 23 : lit une fois la page `lien` des offres sans lieu (GET seul) et montre les indices de lieu."""
import html
import json
import re
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parent.parent
L = json.loads((R / "projets/sailingmore/stages.json").read_text(encoding="utf-8"))["offres"]
MOTS = re.compile(
    r"\b(BVI|British Virgin Islands|Tortola|Road Town|Nanny Cay|Split|Trogir|Dubrovnik|Croatia|Annapolis|"
    r"Grenada|St\.? Martin|Antigua|Greece|Lefkas|Lefkada|Athens|Italy|Thailand|Phuket|Bahamas|Belize|"
    r"departs? from|departure port|meet(?:ing point| in)|based (?:in|at|out of)|home port|"
    r"port de départ|au départ de|base (?:à|de)|basée? à|La Rochelle|Lorient|Hyères|Marseille|Brest|"
    r"Arzon|Crouesty|Vannes|La Trinité|Saint-Malo|Les Sables)\b", re.I)

for i, o in enumerate(L):
    if o.get("lieu"):
        continue
    r = subprocess.run(["curl", "-sL", "--max-time", "25", "-w", "\n%{http_code}", o["lien"]],
                       capture_output=True).stdout.decode("utf-8", "replace")
    corps, _, code = r.rpartition("\n")
    def net(s):
        return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    sans = re.sub(r"(?is)<(script|style|nav|header|footer)\b.*?</\1>", " ", corps)
    tete = [net(x)[:200] for x in re.findall(r"(?is)<(?:title|h1)[^>]*>(.*?)</(?:title|h1)>", corps)[:3]]
    meta = re.findall(r'(?is)<meta[^>]+(?:name="description"|property="og:description")[^>]+content="([^"]*)"', corps)[:1]
    t = net(sans)
    print(f"== {i} [{code}] {o['ecole_slug']} | {o['titre']} | hors_offre={bool(o.get('hors_offre'))} | {len(t)}")
    if code != "200":
        continue
    print("  tête:", tete, [html.unescape(m)[:200] for m in meta])
    vus = 0
    fin = -1
    for m in MOTS.finditer(t):
        if m.start() < fin:
            continue
        fin = m.end() + 160
        print("   …", t[max(0, m.start() - 90):fin])
        vus += 1
        if vus >= 7:
            break
