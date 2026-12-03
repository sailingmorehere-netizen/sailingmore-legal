# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Données structurées (JSON-LD) : une seule source pour toutes les pages générées.

Règle : un seul bloc <script type="application/ld+json"> par page, un seul objet {"@context", "@graph": [...]}.
Chaque générateur appelle `bloc(page, nom_fil, *autres_noeuds)` et colle la chaîne dans le <head>.
Rien d'inventé : pas de note, pas d'avis, pas de prix.
"""
from __future__ import annotations

import json
import re

SITE = "https://sailingmore.fr"
NOM = "Sailing More"
LANGUE = "fr"
ORG_ID = f"{SITE}/#organisation"
SITE_ID = f"{SITE}/#site"


# Profils officiels, ceux que la page d'accueil lie déjà. Relevé 25/11/2026 : Facebook, Telegram et X
# répondent 200 avec le nom « Sailing More » ; YouTube répond 200 sans titre lisible ; Instagram
# répond 429 (mesure impossible) — à revérifier à la main avant publication.
SAME_AS = [
    "https://www.facebook.com/SailingMore",
    "https://www.instagram.com/sailingmorehere/",
    "https://www.youtube.com/@SailingMore",
    "https://t.me/sailingmorehere",
    "https://x.com/SailingMore",
]


def organisation() -> dict:
    return {"@type": "Organization", "@id": ORG_ID, "name": NOM, "url": f"{SITE}/",
            "logo": f"{SITE}/icon-512.png", "sameAs": list(SAME_AS)}


def site_web() -> dict:
    return {"@type": "WebSite", "@id": SITE_ID, "name": NOM, "url": f"{SITE}/",
            "inLanguage": LANGUE, "publisher": {"@id": ORG_ID}}


def fil(page: str, nom: str) -> dict:
    """BreadcrumbList « Accueil > page ». `page` = nom de fichier (« cours.html »)."""
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": nom, "item": f"{SITE}/{page}"}]}


ACCUEIL = {"fr": "Accueil", "en": "Home", "de": "Startseite", "it": "Home", "es": "Inicio", "pt": "Início"}


def fil_de(*paires: tuple[str, str]) -> dict:
    """BreadcrumbList à partir de couples (nom, adresse absolue), accueil compris."""
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(paires, 1)]}


def bateau(b: dict, url: str, images: list[dict]) -> dict:
    """La fiche d'un modèle de bateau. schema.org n'a pas de type « Boat » : `Vehicle` (sous-type de
    Product). Aucun prix, aucun avis. Un champ absent de la donnée reste absent ; une cote donnée
    comme borne (≥, ≤) devient minValue / maxValue, jamais une valeur exacte."""
    bornes = b.get("bornes") or {}

    def quantite(champ: str, unite: str, **plus) -> dict:
        cle = {"≥": "minValue", "≤": "maxValue"}.get(bornes.get(champ), "value")
        return {**plus, cle: b[champ], "unitCode": unite}

    n = {"@type": "Vehicle", "@id": f"{url}#bateau", "name": b["nom"], "url": url}
    if images:
        n["image"] = [f"{SITE}/{i['fichier'].lstrip('/')}" for i in images]
    if b.get("constructeur"):
        n["manufacturer"] = {"@type": "Organization", "name": b["constructeur"]}
    if b.get("production_debut"):
        n["productionDate"] = str(b["production_debut"])
    cotes = [quantite(c, "MTR", **{"@type": "PropertyValue", "name": nom})
             for c, nom in (("loa_m", "Longueur hors-tout"), ("hull_length_m", "Longueur de coque")) if b.get(c)]
    if cotes:
        n["additionalProperty"] = cotes
    if b.get("beam_m"):
        n["width"] = quantite("beam_m", "MTR", **{"@type": "QuantitativeValue"})
    if b.get("deplacement_kg"):
        n["weight"] = quantite("deplacement_kg", "KGM", **{"@type": "QuantitativeValue"})
    return n


_EN_LIGNE = re.compile(r"\b(online|en ligne|e-?learning|webinar|distance learning|à distance)\b", re.I)


def cours(o: dict, url: str, ecole: str, iso2: str = "") -> dict:
    """Une offre de stage en `Course`. La description n'assemble que des champs présents dans l'offre."""
    jour = lambda d: "/".join(reversed(d.split("-")))
    debut, fin, lieu, duree = o.get("debut"), o.get("fin"), o.get("lieu"), o.get("duree_jours")
    phrase = [f"Stage proposé par {ecole}"]
    if lieu:
        phrase.append(f"lieu : {lieu}" + (f" ({o['pays_nom']})" if o.get("pays_nom") and o["pays_nom"] != lieu else ""))
    if debut:
        phrase.append(f"du {jour(debut)} au {jour(fin)}" if fin and fin != debut else f"le {jour(debut)}")
    if duree:
        phrase.append(f"durée : {duree:g} jour{'s' if duree > 1 else ''}")
    n = {"@type": "Course", "name": o.get("titre") or "", "url": url, "description": ", ".join(phrase) + ".",
         "provider": {"@type": "Organization", "name": ecole}}
    if o.get("prix") is not None:
        offre = {"@type": "Offer", "price": o["prix"], "priceCurrency": o.get("devise") or "EUR"}
        if o["prix"] > 0:
            offre["category"] = "Paid"
        if o.get("lien"):
            offre["url"] = o["lien"]
        n["offers"] = offre
    seance = {}
    if debut:
        seance["startDate"] = debut
        if fin:
            seance["endDate"] = fin
    if lieu:
        adresse = {"@type": "PostalAddress", "addressLocality": lieu}
        if iso2:
            adresse["addressCountry"] = iso2
        seance["location"] = {"@type": "Place", "name": lieu, "address": adresse}
        if not _EN_LIGNE.search(o.get("titre") or ""):
            seance["courseMode"] = "Onsite"
    if duree and duree == int(duree):
        seance["courseWorkload"] = f"P{int(duree)}D"
    if seance:
        n["hasCourseInstance"] = {"@type": "CourseInstance", **seance}
    return n


def bloc(*noeuds: dict) -> str:
    """La balise <script> complète. `</` est échappé pour ne jamais fermer le script."""
    brut = json.dumps({"@context": "https://schema.org", "@graph": list(noeuds)},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{brut}</script>'


def social(page: str, titre: str, description: str) -> str:
    """Balises Open Graph / Twitter, mêmes valeurs d'image que l'accueil (og-image.jpg 1200x630)."""
    from html import escape as e
    t, d, u = e(titre, quote=True), e(description, quote=True), f"{SITE}/{page}"
    img = f"{SITE}/og-image.jpg"
    return (f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">'
            f'<meta property="og:url" content="{u}"><meta property="og:type" content="website">'
            f'<meta property="og:locale" content="fr_FR"><meta property="og:site_name" content="{NOM}">'
            f'<meta property="og:image" content="{img}"><meta property="og:image:width" content="1200">'
            f'<meta property="og:image:height" content="630">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{img}">')


def page_simple(page: str, nom: str) -> str:
    return bloc(fil(page, nom))
