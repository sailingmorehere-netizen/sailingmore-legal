import json
from pathlib import Path
p = Path(__file__).resolve().parent / "bateaux_cotes.json"
d = json.loads(p.read_text(encoding="utf-8"))
NOTE = {
    "x35": "occasion seulement (le constructeur ne publie plus de tarif neuf) ; l'annonce X-Yachts relevée le 02/12/2026 indique « Sold », donc aucun prix public",
    "imoca": "construction sur mesure, aucun tarif public ; budgets non sourcés exclus",
    "ultim": "construction sur mesure, aucun tarif public ; budgets non sourcés exclus",
}
DEF = "prix neuf variable selon le revendeur, l'équipement et l'année ; aucun relevé daté et sourcé fait au 02/12/2026, donc pas de chiffre affiché"
for slug, b in d["bateaux"].items():
    b["prix_moyen_eur"] = None
    b["prix_note"] = NOTE.get(slug, DEF)
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
