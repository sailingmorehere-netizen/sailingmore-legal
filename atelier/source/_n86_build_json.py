"""Tâche 86 : assemble scripts/cas-de-regate.json depuis les deux lots, et refuse tout cas dont une référence
n'est pas retrouvée dans le texte des RCV 2025-2028 (tmp_n86/rrs.txt, extrait du PDF officiel).

    python3 scripts/_n86_build_json.py
"""
import json, re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from _n86_cas_a import CAS_A
from _n86_cas_b import CAS_B

LANGUES = ["fr", "en", "de", "it", "es", "pt"]
PDF = "https://www.sailing.org/wp-content/uploads/2026/04/2025-2028-RRS-with-Changes-and-Corrections.pdf"
VERIFIE = "2026-12-02"
TXT = ICI.parent / "tmp_n86" / "rrs.txt"

MOMENTS = {
    "depart": {"fr": "Départ", "en": "Start", "de": "Start", "it": "Partenza", "es": "Salida", "pt": "Partida"},
    "bouee": {"fr": "Bouée", "en": "Mark", "de": "Marke", "it": "Boa", "es": "Baliza", "pt": "Bóia"},
    "arrivee": {"fr": "Arrivée", "en": "Finish", "de": "Ziel", "it": "Arrivo", "es": "Llegada", "pt": "Chegada"},
    "annulation": {"fr": "Annulation et report", "en": "Abandonment and postponement", "de": "Abbruch und Verschiebung",
                   "it": "Annullamento e rinvio", "es": "Anulación y aplazamiento", "pt": "Anulação e adiamento"},
    "penalite": {"fr": "Pénalités et réclamations", "en": "Penalties and protests", "de": "Strafen und Proteste",
                 "it": "Penalità e proteste", "es": "Penalizaciones y protestas", "pt": "Penalizações e protestos"},
    "securite": {"fr": "Sécurité", "en": "Safety", "de": "Sicherheit", "it": "Sicurezza", "es": "Seguridad", "pt": "Segurança"},
}
# Les pavillons à lettre s'affichent tels quels ; les autres ont un nom par langue.
PAVILLONS = {
    "CLASSE": {"fr": "Pavillon de classe", "en": "Class flag", "de": "Klassenflagge", "it": "Bandiera di classe", "es": "Bandera de clase", "pt": "Bandeira de classe"},
    "NOIR": {"fr": "Noir", "en": "Black", "de": "Schwarz", "it": "Nera", "es": "Negra", "pt": "Preta"},
    "PREMIER-SUBSTITUT": {"fr": "Premier substitut", "en": "First Substitute", "de": "1. Wiederholung", "it": "Primo ripetitore", "es": "Primer repetidor", "pt": "Primeiro repetidor"},
    "ORANGE": {"fr": "Orange", "en": "Orange", "de": "Orange", "it": "Arancione", "es": "Naranja", "pt": "Laranja"},
    "BLEU": {"fr": "Bleu", "en": "Blue", "de": "Blau", "it": "Blu", "es": "Azul", "pt": "Azul"},
    "JAUNE": {"fr": "Jaune", "en": "Yellow", "de": "Gelb", "it": "Gialla", "es": "Amarilla", "pt": "Amarela"},
    "NUM": {"fr": "Guidon 1–9", "en": "Numeral pennant 1–9", "de": "Zahlenstander 1–9", "it": "Guidone 1–9", "es": "Gallardete 1–9", "pt": "Galhardete 1–9"},
}


def main() -> int:
    if not TXT.exists():
        print("ÉCHEC · tmp_n86/rrs.txt absent : lancer _n86_fetch.py puis _n86_txt.py")
        return 1
    texte = TXT.read_text(encoding="utf-8")
    lignes = [l.strip() for l in texte.splitlines()]
    pb, cas, vus = [], [], set()

    def regle_existe(r: str) -> bool:
        if re.fullmatch(r"\d+", r):
            return any(re.match(rf"^{r} [A-Z]{{2,}}", l) for l in lignes)
        return any(l.startswith(r + " ") for l in lignes)

    def def_existe(nom: str) -> bool:
        return any(l.startswith(nom + " ") for l in lignes)

    for e in CAS_A + CAS_B:
        cid, moment, pav, ref, defs, sig = e[:6]
        textes = e[6:]
        if cid in vus:
            pb.append(f"{cid} : id en double")
        vus.add(cid)
        if moment not in MOMENTS:
            pb.append(f"{cid} : moment inconnu {moment}")
        if len(textes) != 6:
            pb.append(f"{cid} : {len(textes)} langues au lieu de 6")
            continue
        for p in pav:
            if len(p) > 1 and p not in PAVILLONS and p != "AP":
                pb.append(f"{cid} : pavillon inconnu {p}")
        jetons = [t.strip() for t in ref.split(";") if t.strip()]
        for t in jetons:
            if not regle_existe(t):
                pb.append(f"{cid} : règle {t} introuvable dans le PDF")
        for d in defs:
            if not def_existe(d):
                pb.append(f"{cid} : définition {d} introuvable dans le PDF")
        if not jetons and not defs and not sig:
            pb.append(f"{cid} : aucune référence — un cas sans référence ne s'écrit pas")
        o = {"id": cid, "moment": moment, "pavillons": pav,
             "titre": {}, "situation": {}, "reponse": {}}
        for l, (t, s, r) in zip(LANGUES, textes):
            if not (t.strip() and s.strip() and r.strip()):
                pb.append(f"{cid} : champ vide en {l}")
            o["titre"][l], o["situation"][l], o["reponse"][l] = t, s, r
        o.update({"reference": " ; ".join(jetons), "definitions": defs, "signaux": bool(sig),
                  "case_book": [], "source_url": PDF, "verifie_le": VERIFIE})
        cas.append(o)

    if pb:
        for p in pb:
            print("ÉCHEC · " + p)
        return 1
    ordre = list(MOMENTS)
    cas.sort(key=lambda c: ordre.index(c["moment"]))  # tri stable : l'ordre d'écriture reste dans le moment
    sortie = {
        "_note": "Tâche 86. Textes à nous ; rien du Case Book n'est recopié (copyright World Sailing). "
                 "Chaque règle citée a été retrouvée dans le texte extrait du PDF officiel le 02/12/2026. "
                 "case_book : vide tant qu'aucun numéro de cas n'a été vérifié sur le Case Book.",
        "langues": LANGUES, "edition": {"libelle": "2025-2028", "corrections": "2026-04-20", "pdf": PDF, "consulte_le": VERIFIE},
        "moments": MOMENTS, "pavillons": PAVILLONS, "cas": cas}
    (ICI / "cas-de-regate.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    par = {}
    for c in cas:
        par[c["moment"]] = par.get(c["moment"], 0) + 1
    print(f"OK · {len(cas)} cas · " + " · ".join(f"{k} {v}" for k, v in par.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
