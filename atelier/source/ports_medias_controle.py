"""Contrôle hebdomadaire des webcams de `projets/sailingmore/ports-medias.json` (tâche 83).

Pour chaque port qui porte une webcam : GET (lecture seule, aucune écriture vers l'extérieur).
 - réponse 2xx/3xx  -> `verifie_le` = aujourd'hui ;
 - échec (4xx/5xx/réseau) -> la webcam est retirée de la fiche et rangée sous `retirees`
   avec la cause, pour qu'on ne la remette pas sans revérifier ; la photo reste.
Un échec réseau global (aucune URL ne répond, DNS coupé) ne retire RIEN : on ne vide pas
la liste parce que la machine est hors ligne.

Usage : python3 scripts/ports_medias_controle.py [--a-blanc]
Ensuite : python3 scripts/ports_fiches.py pour régénérer (aucun téléchargement).
"""
import datetime
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

FICHIER = Path("/opt/data/projets/sailingmore/ports-medias.json")
UA = "SailingMoreControle/1.0 (verification de liens)"


def repond(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return True, str(r.status)
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}"
    except Exception as e:  # réseau, DNS, TLS, délai
        return None, type(e).__name__


def main():
    a_blanc = "--a-blanc" in sys.argv
    data = json.loads(FICHIER.read_text(encoding="utf-8"))
    ports = data.get("ports", {})
    auj = datetime.date.today().isoformat()
    resultats = {pid: repond(m["webcam"]["url"]) for pid, m in ports.items()
                 if (m.get("webcam") or {}).get("url")}
    if resultats and all(ok is None for ok, _ in resultats.values()):
        print("Aucune webcam joignable et aucune réponse HTTP : réseau suspect, rien n'est retiré.")
        return 1
    vivantes = retirees = 0
    for pid, (ok, cause) in resultats.items():
        m = ports[pid]
        if ok:
            m["webcam"]["verifie_le"] = auj
            vivantes += 1
        else:
            m.setdefault("retirees", []).append({**m.pop("webcam"), "retiree_le": auj, "cause": cause})
            retirees += 1
    print(f"{len(resultats)} webcams contrôlées : {vivantes} vivantes, {retirees} retirées.")
    if not a_blanc:
        FICHIER.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
