#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Construit `comparatif-team-building.html` (tâche 26) : les seules offres à prix publié, classées.

Mêmes données et même gabarit que `teambuilding_page.py`. Deux classements séparés, parce qu'un prix
par personne ne se compare pas à un prix par bateau ou par groupe ; chacun va du plus bas au plus haut
prix au jour. La taxe (HT, TTC, non précisée) est affichée, jamais recalculée. Une devise autre que
l'euro garde son montant ; l'équivalent « ≈ € » (taux de `stages.json`) sert au classement.

    python3 scripts/comparatif_teambuilding_page.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teambuilding_page as TB  # noqa: E402
import teambuilding_textes as TX  # noqa: E402

PAGE = "comparatif-team-building.html"
GROUPES = (("personne", ("personne",)), ("bateau", ("bateau", "groupe")))


def _taux() -> tuple[dict, str]:
    s = json.loads(TB.SP.JSON.read_text(encoding="utf-8"))
    return s.get("taux") or {}, s.get("releve") or s.get("maj") or ""


def lignes(d: dict | None = None) -> list[dict]:
    d = d if d is not None else TB.charger()
    taux, _ = _taux()
    out = []
    for o in d["offres"]:
        if not o.get("prix_publie"):
            continue
        # Devise sans taux : KeyError voulu, on ne classe pas un montant qu'on ne sait pas comparer.
        eur = o["prix"] * (1 if o["devise"] == "EUR" else taux[o["devise"]])
        j = o.get("duree_jours") or 0
        out.append(dict(o, _eur=eur, _jour=eur / j if j else None))
    out.sort(key=lambda o: (o["_jour"] is None, o["_jour"] or 0, o["_eur"], o["cle"]))
    return out


def _ligne(o: dict, date_taux: str) -> str:
    t, e = TB.t, TB.e
    eq = ("<small>" + t("equivalent", sub=(f'{o["_eur"]:.0f}', TB.date_fr(date_taux))) + "</small>"
          if o["devise"] != "EUR" else "")
    jour = (t("des") + " " if o.get("prix_a_partir") else "") + f'{o["_jour"]:.0f} €' if o["_jour"] else "—"
    cond = "c:" + o["cle"]
    detail = "<small>" + t(cond) + "</small>" if cond in TX.T["fr"] else ""
    return (f'<tr data-offre="{e(o["cle"])}" {TB.attributs(o)}>'
            f'<td class="stage"><strong>{TB.titre_offre(o)}</strong>'
            f'<small>{e(o["prestataire"])} · {TB.lieu(o["ville"])}, {TB.lieu(o["pays"])}</small>{detail}</td>'
            f'<td>{TB.prix(o)}{eq}</td><td class="n">{jour}</td><td class="n">{TB.duree(o)}</td>'
            f"<td>{TB.groupe(o)}</td><td>{TB.date_fr(o['verifie'])}</td>"
            f'<td><a href="{e(o["lien"])}" rel="nofollow noopener" target="_blank">{t("voir")}</a></td></tr>')


def construire(d: dict | None = None) -> str:
    d = d if d is not None else TB.charger()
    avec = lignes(d)
    sans = len(d["offres"]) - len(avec)
    _, date_taux = _taux()
    t = TB.t
    tables = ""
    for nom, unites in GROUPES:
        lot = [o for o in avec if o["prix_unite"] in unites]
        if not lot:
            continue
        tetes = "".join(t(k, "th") for k in ("col_offre", "col_prix", "col_jour", "col_duree", "col_groupe", "col_releve"))
        tables += (f"<section data-groupe>{t('h_' + nom, 'h2')}<div class=\"tab\"><table><thead><tr>{tetes}<th></th></tr></thead>"
                   "<tbody>" + "".join(_ligne(o, date_taux) for o in lot) + "</tbody></table></div></section>")
    corps = (t("vers_offres", "a", attrs=' class="retour" href="team-building.html"')
             + t("comp_titre", "h1") + t("comp_chapo", "p", attrs=' class="chapo"')
             + TB.filtres(avec)
             + f'<p class="compte" id="compte" role="status" aria-live="polite">{len(avec)} / {len(avec)}</p>'
             + tables + t("aucune", "p", attrs=' class="aucune" id="aucune" hidden')
             + t("sans_prix", "p", sub=(sans,), attrs=' class="sans-prix"')
             + t("pied", "p", attrs=' class="pied"'))
    return TB.gabarit(PAGE, "comp", "Team building voile : comparatif des prix | Sailing More",
                      f"{len(avec)} offres de team building à la voile à prix publié, classées par prix au jour : "
                      "par personne d'un côté, par bateau ou groupe de l'autre.", corps)


def ecrire_page(dossier: Path) -> int:
    dossier.mkdir(parents=True, exist_ok=True)
    d = TB.charger()
    import tete_page  # noqa: PLC0415  (tâche 31 : la page lancée seule garde canonical et hreflang)
    (dossier / PAGE).write_text(tete_page.appliquer(construire(d), PAGE), encoding="utf-8")
    return len(lignes(d))


if __name__ == "__main__":
    print(ecrire_page(TB.SP.ICI / "projets/sailingmore/site"), "offre(s) comparées")
