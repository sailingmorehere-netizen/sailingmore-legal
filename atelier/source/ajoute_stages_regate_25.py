#!/usr/bin/env python3
"""Tâche 25 (30/11/2026) : stages de formation à la régate, posés dans stages.json avec `regate: true`.

Chaque prix a été lu le 30/11/2026 sur la page de l'école ou du club (lecture HTTP du HTML). Idempotent :
une offre déjà présente (même lien + titre) n'est pas ajoutée deux fois. Écartés : participations à une
épreuve, tarifs antérieurs à 2026, sélections sur invitation, annuaires, théorie en ligne.
"""
import json
import shutil
from datetime import date, timedelta
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "projets/sailingmore/stages.json"
LU = "2026-11-30"
BCE = {"PLN": 4.4740, "SEK": 11.2320, "NOK": 10.7135, "DKK": 7.4736}
PAYS = {"FRA": "France", "CHE": "Suisse", "GBR": "Royaume-Uni", "ITA": "Italie", "DEU": "Allemagne",
        "AUT": "Autriche", "HRV": "Croatie", "ESP": "Espagne", "PRT": "Portugal", "POL": "Pologne",
        "SWE": "Suède", "NOR": "Norvège", "DNK": "Danemark", "IRL": "Irlande", "SVN": "Slovénie"}
LANGUE = {"FRA": "fr", "CHE": "de", "GBR": "en", "ITA": "it", "DEU": "de", "AUT": "de", "HRV": "en",
          "ESP": "es", "PRT": "pt", "POL": "pl", "SWE": "sv", "NOR": "no", "DNK": "da", "IRL": "en"}
S2026 = "tarif et calendrier 2026 affichés par l'école ; dates suivantes chez l'école"

OFFRES: list[dict] = []


def ecole(nom, slug, pays, lieu, lat, lon, langue=None, destination=None):
    def offre(titre, prix, devise, lien, jours=None, texte="", debut=None, fin=None, niveau=None, phrase=""):
        dest = destination or pays
        OFFRES.append({"ecole": nom, "ecole_slug": slug, "ecole_pays": pays, "ecole_pays_nom": PAYS[pays],
                       "langue": langue or LANGUE[pays], "langue_src": "pays", "titre": titre, "lieu": lieu,
                       "region": PAYS[dest], "pays": dest, "pays_nom": PAYS[dest], "niveau": niveau,
                       "debut": debut, "fin": fin, "prix": float(prix), "devise": devise, "duree_jours": jours,
                       "duree_texte": texte, "type": "apprentissage", "regate": True, "lien": lien,
                       "lat": lat, "lon": lon, "precision": "ville", "prix_releve": float(prix),
                       **({"prix_note": phrase} if phrase else {})})
    return offre


# --- France ---------------------------------------------------------------------------------
o = ecole("Deauville Yacht Club", "deauville-yc", "FRA", "Deauville", 49.36, 0.07)
o("Entraînement monotype J80, le week-end (tarif par bateau)", 580, "EUR",
  "https://www.deauville-yachtclub.fr/ecole-de-voile/entrainements-monotype/", 2,
  "week-end, d'octobre à mars ; prix par J80, licence FFV en plus", phrase="580 € le week-end par J80")
o = ecole("Voile en Presqu'île", "voile-en-presqu-ile", "FRA", "Camaret-sur-Mer", 48.28, -4.59)
for j, p in ((2, 500), (3, 700)):
    o(f"Stage régate {j} jours, adulte (hors vacances scolaires)", p, "EUR",
      "https://www.voile-en-presqu-ile.fr/stage/regate/", j, "grille 2026 ; licence FFV en plus")
o = ecole("Guides du Grand Large", "guides-grand-large", "FRA", "La Trinité-sur-Mer", 47.59, -3.03)
o("Week-end d'entraînement à la régate, place individuelle", 350, "EUR",
  "https://guidesdugrandlarge.fr/regates/entrainement/", 2, "1 week-end")
o("Cursus d'entraînement à la régate, 4 week-ends, place individuelle", 1050, "EUR",
  "https://guidesdugrandlarge.fr/regates/entrainement/", 8, "4 week-ends")
o = ecole("Société Nautique de La Trinité-sur-Mer", "snt-la-trinite", "FRA", "La Trinité-sur-Mer", 47.585, -3.025)
o("J70 : perfectionnement, entraînement et préparation à la régate", 310, "EUR",
  "https://snt-voile.org/ecole-de-voile/stage/j-70-navigation-en-equipage", 3, "3 jours ; passeport voile et adhésion en plus")
o = ecole("Hozen", "hozen", "FRA", "Lorient", 47.73, -3.37)
o("Stage régate à Lorient : entraînement et deux régates de club", 755, "EUR",
  "https://www.hozen.fr/entrainements-regate-bateau-lorient-bretagne/", 3,
  "3 jours ; l'école affiche « à partir de 755 € »", phrase="à partir de 755 €")
o = ecole("Bretagne Atlantic Yachting", "bretagne-atlantic-yachting", "FRA", "Port-Louis (Lorient)", 47.71, -3.35)
o("Stage de régate : réglages, spi et tactique sur les régates bretonnes", 750, "EUR",
  "http://www.bretagne-atlantic-yachting.eu/stages/stage-regate/", 5, "5 à 6 jours selon l'épreuve", niveau="confirme")

# --- Suisse ---------------------------------------------------------------------------------
o = ecole("ZigZag Sailing", "zigzag-sailing", "CHE", "Genève (Port-Noir)", 46.21, 6.17, "fr")
o("Stage régate sur Surprise : cursus de saison sur le Léman", 750, "CHF",
  "https://zigzag-sailing.ch/perfectionnement-voile-regate/", None, "7 à 8 soirées ; " + S2026, niveau="confirme")
o = ecole("Swiss Sailing Academy (Clauberg Yachting)", "clauberg", "CHE", "Seedorf (Urnersee)", 46.89, 8.61)
o("Regattakurs Basic", 400, "CHF", "https://clauberg-yachting.com/de/shop/products/62", 1, "prix par jour de cours")
o("Regattakurs Advanced", 400, "CHF", "https://clauberg-yachting.com/de/shop/products/63", 1, S2026)
o = ecole("Saphire Segelschule", "saphire", "CHE", "Suisse", 47.0, 8.6)
o("Regattatraining, leçon à deux (par personne)", 275, "CHF", "https://www.saphire.swiss/regattatraining", None,
  "leçon d'environ 2 h 30")

# --- Royaume-Uni ----------------------------------------------------------------------------
o = ecole("Unity Sailing", "unity-sailing", "GBR", "Hamble", 50.86, -1.31)
o("Sunfast Training Weekend", 425, "GBP", "https://www.unitysailing.com/", 2, "week-end ; « from £425 »", niveau="debutant")
o("Spinnakers, Foredeck & Pit Training (race crew)", 375, "GBP", "https://www.unitysailing.com/", 2, "week-end ; « from £375 »")
o("Double Handed & Race Skipper Training", 575, "GBP", "https://www.unitysailing.com/events/2-days-dh-training", 2, "2 jours ; « from £575 »")
o("Saturday Race Training & Sunday Series Racing", 425, "GBP", "https://www.unitysailing.com/events/training-series-racing", None, "samedi d'entraînement et série du dimanche ; « from £425 »")
o = ecole("London School of Sailing", "lss", "GBR", "Hamble", 50.858, -1.315)
o("Yacht Race Training Weekend", 425, "GBP", "https://www.londonschoolofsailing.co.uk/new-event-store/p/events/training/race-training-weekend", 2, "week-end")
o = ecole("Itchenor Sailing Club", "itchenor-sc", "GBR", "Itchenor", 50.80, -0.87)
o("RYA Start Racing (temporary members)", 200, "GBP", "https://www.itchenorsc.co.uk/training/rya-courses-class-training", 2, "2 jours")
o = ecole("Blackpool & Fleetwood Yacht Club", "bfyc", "GBR", "Skippool", 53.89, -2.99)
o("RYA Start Racing (non-members)", 120, "GBP", "https://bfyc.org.uk/rya_dinghy_courses")
o = ecole("Queen Mary Sailing Club", "queen-mary-sc", "GBR", "Ashford (Londres)", 51.42, -0.46)
o("Introduction to keelboat racing (RS21)", 160, "GBP", "https://www.queenmary.org.uk/keelboating/keelboat-sailing-courses/", 1, "1 journée")
o = ecole("Royal Lymington YC Training", "rlymyc-training", "GBR", "Lymington", 50.75, -1.53)
o("RYA Start Racing (non members)", 225, "GBP", "https://www.rlymyctraining.org.uk/rya-start-racing", 2, "2 jours")
o = ecole("Camel Sailing and Powerboat Centre", "camel-sailing", "GBR", "Rock (Cornouailles)", 50.54, -4.92)
o("Dinghy Start Racing (group booking)", 240, "GBP", "https://www.camelsailing.co.uk/product/dinghy-start-racing/", 2, "au moins 2 jours")
o = ecole("Andrew Simpson Performance Academy", "as-performance-academy", "GBR", "Portland (WPNSA)", 50.57, -2.45)
B = "https://asperformanceacademy.org/event/"
for slug, titre, d1, d2, p in (
        ("athena-pathway-u18-open-training-2", "Athena Pathway U18 Open Training (WASZP)", "2026-12-12", "2026-12-13", 150),
        ("athena-pathway-u18-open-training-3", "Athena Pathway U18 Open Training (WASZP)", "2027-01-09", "2027-01-10", 150),
        ("ilca-6-group-2", "ILCA 6 Group winter training weekend", "2027-01-16", "2027-01-17", 150),
        ("ilca-6-group-3", "ILCA 6 Group winter training weekend", "2027-01-30", "2027-01-31", 150),
        ("ilca-6-group-4", "ILCA 6 Group winter training weekend", "2027-02-27", "2027-02-28", 150),
        ("ilca-6-group-5", "ILCA 6 Group training weekend", "2027-04-17", "2027-04-18", 150),
        ("ilca-4-group-half-term-open-training", "ILCA 4 Half Term Open Training", "2027-02-15", "2027-02-18", 300),
        ("waszp-group-training-afp-performance-open-training", "WASZP Performance Open Training", "2027-02-27", "2027-02-28", 150),
        ("waszp-group-training-afp-performance-open-training-2", "WASZP Performance Open Training", "2027-03-20", "2027-03-21", 150)):
    j = (date.fromisoformat(d2) - date.fromisoformat(d1)).days + 1
    o(titre, p, "GBP", B + slug + "/", j, f"{j} jours, jeunes coureurs", d1, d2)

# --- Italie ---------------------------------------------------------------------------------
o = ecole("Orza Scuola Vela", "orza", "ITA", "La Spezia", 44.10, 9.83)
U = "https://www.orzascuolavela.it/301/corso-regata-mare"
o("Corso regata : 2 weekend di allenamento e 2 di regata", 590, "EUR", U, 8, "4 week-ends")
o("Corso regata : 2 weekend di allenamento e 3 di regata", 690, "EUR", U, 10, "5 week-ends")
o("Corso regata : weekend singolo", 170, "EUR", U, 2, "1 week-end")
o = ecole("Laboratorio Nautico", "laboratorio-nautico", "ITA", "Fiumicino", 41.77, 12.23)
U = "https://www.laboratorionautico.it/corso-regata-2026-2027/"
o("Corso regata 2026/2027 : campionato completo (10 allenamenti, 9 regate)", 1450, "EUR", U, None, "saison d'hiver 2026/2027")
o("Corso regata 2026/2027 : mezzo campionato (5 allenamenti, 5 regate)", 800, "EUR", U, None, "demi-saison")
o("Corso regata 2026/2027 : un allenamento e una regata", 160, "EUR", U, 2, "1 entraînement et 1 régate")
o = ecole("Fortek Nautica", "fortek-nautica", "ITA", "San Benedetto del Tronto", 42.95, 13.89)
U = "https://www.forteknautica.it/academy/scuola-di-regate/"
for t in ("Corso regate Base", "Corso regate Avanzato", "Regolamento di regata", "Tattica e strategia di regata"):
    o(f"Scuola di regate : {t}", 600, "EUR", U, None, "6 leçons théoriques et pratiques")
o = ecole("Univela Sailing (Campione)", "univela", "ITA", "Campione del Garda", 45.76, 10.75, "en")
o("Garda Match Race Academy : corso base", 200, "EUR", "https://www.campioneunivela.it/en/courses/match-race/", 2, "2 jours, cours seul")
o("Garda Optimist Academy : clinic di regata (3 giorni)", 300, "EUR", "https://www.campioneunivela.it/en/courses/garda-optimist-academy/", 3, "« from € 300 » ; " + S2026)

# --- Allemagne, Autriche, Croatie -----------------------------------------------------------
o = ecole("DHH Chiemsee Yachtschule", "dhh", "DEU", "Prien am Chiemsee", 47.86, 12.37)
o("Regatta-Training J/80, 1 Woche (extern)", 795, "EUR", "https://www.dhh.de/segelkurse/regatta-training-1-woche/", 6,
  "externe avec déjeuner ; adhésion DHH requise", "2027-04-25", "2027-05-01")
o = ecole("Käpt'n Prüsse", "kaptn-prusse", "DEU", "Hamburg", 53.56, 10.00)
o("J/70 Regatta Intensiv-Workshop für Einsteiger", 390, "EUR", "https://pruesse.de/produkt/j70-workshop-wochenende-j/", 2, "week-end ; dates 2027 à venir", niveau="debutant")
o = ecole("Yacht-Club Nürnberg", "ycn", "DEU", "Brombachsee", 49.13, 10.93)
U = "https://www.ycn.de/segeln/j-70/anmeldung-j-70-training/"
o("J/70 Regatta-Kurs, alle drei Termine (Nichtmitglieder)", 390, "EUR", U, None, "3 séances ; " + S2026)
o("J/70 Regatta-Kurs, Einzeltermin (Nichtmitglieder)", 150, "EUR", U, 1, S2026)
o = ecole("Segelschule Skipper", "segelschule-skipper", "DEU", "Niendorf (Ostsee)", 53.99, 10.81)
o("Regattatraining Katamaran und Laser (Pfingsten)", 445, "EUR", "https://segelschule-skipper.de/kurse/regattatraining/", 4,
  "du vendredi au lundi de Pentecôte ; prochaine date chez l'école")
o = ecole("seaschool.de", "seaschool", "DEU", "Palma de Mallorca", 39.57, 2.63, destination="ESP")
o("Gennaker- und Regatta-Training Mallorca", 600, "EUR", "https://www.seaschool.de/pro-vip/regattatraining/", 4, "4 jours ; dates sur demande", niveau="confirme")
o = ecole("Stickl Sportcamp", "stickl", "DEU", "Lac de Garde", 45.77, 10.81, destination="ITA")
o("Segeltraining am Gardasee für Clubs und Bootsklassen (4 Tage)", 560, "EUR",
  "https://stickl.com/en/sportprogramm/segeln-gardasee/segel-trainingszentrum/", 4, "charter, entraîneur et bateau suiveur")
o = ecole("IN2THEBLUE", "in2theblue", "AUT", "Punat (Krk)", 45.02, 14.63, destination="HRV")
U = "https://in2theblue.com/regatta-inshore-offshore-training/"
o("Regatta Inshore Training, Einzelplatz", 645, "EUR", U, 3, "3 jours ; dates 2027 chez l'école")
o("Regatta Offshore Training mit Nachtfahrt, Einzelplatz", 815, "EUR", U, 4, "4 jours ; dates 2027 chez l'école")
o("HERizon Women Sail Race Academy, Einzelplatz", 1150, "EUR", "https://in2theblue.com/herizon-women-sail-race-academy/", None,
  "stage féminin ; « ab € 1.150 », frais de base en plus")
o = ecole("blue-2 The Sailing Academy", "blue-2", "AUT", "Punat (Krk)", 45.021, 14.631, destination="HRV")
o("J/70 Performance Camp, Einzelplatz", 600, "EUR", "https://www.blue-2.at/events/j-70-spring-event-2027/", 3,
  "3 jours", "2027-03-15", "2027-03-17")
o = ecole("Sailing360", "sailing360", "HRV", "Pula", 44.87, 13.85)
o("Advanced Sailing Course + Full Moon Offshore Regatta", 600, "EUR",
  "https://www.sailing360.com/en/sailing-school/prices-terms-availability.html", 5, "5 jours", "2027-03-31", "2027-04-04")

# --- Espagne, Portugal ----------------------------------------------------------------------
o = ecole("Escuela de Navegación RCNB", "escuela-rcnb", "ESP", "Barcelona", 41.376, 2.18)
U = "https://escuelarcnb.com/cursos/curso-j70"
o("Curso J70 regatas : día suelto", 70, "EUR", U, 1, "séance de 5 h ; licence en plus")
o("Curso J70 regatas : pack 4 clases", 280, "EUR", U, 4, "4 séances de 5 h")
o("Curso J70 regatas : pack 6 clases", 420, "EUR", U, 6, "6 séances de 5 h")
o = ecole("Reial Club Marítim de Barcelona", "rcm-barcelona", "ESP", "Barcelona", 41.372, 2.183)
o("J80 iniciación a las regatas, no socios (cuota mensual)", 100, "EUR",
  "https://www.maritimbarcelona.org/es/vela-ligera/j80-iniciacio-regates/", None, "tarif mensuel, 11 mois")
o = ecole("Terra Incógnita", "terra-incognita", "PRT", "Lisboa", 38.70, -9.18)
U = "https://terraincognita.pt/vela-navegacao"
for t, p in (("Pré-Competição", 275), ("Competição", 275)):
    o(f"Curso de vela {t}, fim de semana (adultos)", p, "EUR", U, None, "8 séances de 4 h")
for t in ("Pre-Competição", "Competição"):
    o(f"Curso de vela {t} (júnior)", 225, "EUR", U, None, "tarif junior affiché")

# --- Pologne --------------------------------------------------------------------------------
o = ecole("Yacht Club Sharks", "yc-sharks", "POL", "Wrocław", 51.11, 17.06)
U = "https://sharks.pl/szkola-regatowa-sharksa/"
for n, p in ((1, 940), (2, 890), (3, 890)):
    o(f"Szkoła Regatowa, poziom {n} (16 h, opłata miesięczna)", p, "PLN", U, None, "16 h par mois")
o = ecole("OKŻ Olsztyn", "okz-olsztyn", "POL", "Olsztyn", 53.78, 20.45)
o("Szkolenie regatowe Delphia 24 (opłata miesięczna)", 280, "PLN", "https://www.okz.olsztyn.pl/delphia-24/", None, "une séance par semaine")

# --- Nordiques, Irlande ---------------------------------------------------------------------
o = ecole("XSS Seglarskola", "xss", "SWE", "Hönö", 57.69, 11.65)
o("Kappseglingskurs för barn och ungdomar", 1800, "SEK", "https://www.xss.se/segelskola", 5, "une semaine ; " + S2026)
o = ecole("Göteborgs Kungliga Segelsällskap (GKSS)", "gkss", "SWE", "Göteborg", 57.66, 11.84)
o("Kappseglingsskola fortsättning J70", 2250, "SEK",
  "https://eshop.gkss.se/sv/articles/2.40.468/kappseglingsskola-fortsattning-j70-ht26", None, "soirées du lundi, automne 2026")
o = ecole("Kongelig Norsk Seilforening", "kns", "NOR", "Oslo", 59.905, 10.68)
o("Jolle regattakurs (pris per semester)", 2500, "NOK", "https://www.kns.no/kurs-og-seiltilbud/laer-aa-seile/voksne/jolle-regattakurs/", None, "par semestre ; adhésion en plus")
o("J/70 viderekommende og regattakurs (ikke boatpoolmedlem)", 3500, "NOK", "https://app.rubic.no/Public/Events/41578", None, "un week-end et des lundis ; " + S2026)
o = ecole("Kongelig Dansk Yachtklub", "kdy", "DNK", "København", 55.71, 12.59)
o("J/70 kapsejladstræning, 12-18 år", 2750, "DKK", "https://kdy.dk/laer-at-sejle/kapsejladstraening/", None, "saison ; adhésion en plus")
o = ecole("Gilleleje Sejlklub", "gilleleje", "DNK", "Gilleleje", 56.13, 12.31)
o("Kapsejladslinjen i H-både (sæson)", 1500, "DKK", "https://www.gillelejesejlklub.dk/kapsejlads/kapsejladsskolen/", None, "saison")
o = ecole("Horsens Sejlklub", "horsens", "DNK", "Horsens", 55.86, 9.87)
o("Kapsejladsskole i J/70", 1800, "DKK", "https://horsens-sejlklub.dk/kursusprogram-sejler-og-kapsejladsskolen/", None, "mardis d'avril à septembre ; adhésion en plus")
o = ecole("Quest Howth", "quest-howth", "IRL", "Howth", 53.39, -6.07)
o("Team Racing & Match Racing Clinic (junior)", 475, "EUR", "https://questhowth.ie/product/team-racing-match-racing-clinic/", 10, "deux semaines ; " + S2026)
o("Optimist Coaching Clinic (préparation aux championnats)", 150, "EUR", "https://questhowth.ie/product/optimist-coaching-clinic/", 5, S2026)
o("Optimist Coaching Weekend", 155, "EUR", "https://questhowth.ie/product/optimist-coaching-weekend/", 2, "« 155 à 175 € »")
o("Winter ILCA coaching, série complète", 250, "EUR", "https://questhowth.ie/product/winter-ilca-laser-coaching/", None,
  "10 séances, à partir d'octobre ; " + S2026)

# --- Compléments : J/70 à Majorque, Pays-Bas ------------------------------------------------
o = ecole("segelberater.com (Oliver Ochse)", "segelberater", "DEU", "Puerto Pollensa", 39.91, 3.08, destination="ESP")
for d1, d2 in (("2027-03-28", "2027-04-02"), ("2027-04-11", "2027-04-16")):
    o("J70 Regatta Training mit vier J70 auf Mallorca", 660, "EUR",
      "https://www.segelberater.com/j70-gennaker-und-regatta-training-j-70/", 6, "5 jours et un échauffement", d1, d2, niveau="confirme")
o = ecole("Sail & Surf Pollensa", "sail-surf-pollensa", "ESP", "Puerto de Pollença", 39.905, 3.085, "de")
o("J70 Regattatraining für Frauencrews", 660, "EUR",
  "https://www.sailsurf.de/segeln-surfen/kurse/regattasegeln/Helga_Cup", 6, "stage féminin ; date 2027 à confirmer chez l'école")
PAYS["NLD"], LANGUE["NLD"] = "Pays-Bas", "nl"
o = ecole("Rotterdamsche Zeilvereeniging", "rzv-rotterdam", "NLD", "Rotterdam", 51.93, 4.51)
o("Wedstrijdtraining jeugd (Optimist), 5 trainingen", 120, "EUR",
  "https://www.rzv.nl/zeilen/wedstrijdzeilen/training-begeleiding/", 5, "5 dimanches d'entraînement ; bateau en plus")


def main():
    d = json.loads(F.read_text(encoding="utf-8"))
    sauve = F.with_name("stages.json.bak-avant-regate-25")
    if not sauve.exists():
        shutil.copy2(F, sauve)
    taux = d.get("taux") or {}
    modele = {}
    for x in d["offres"]:
        if x.get("devise") != "EUR" and x.get("prix") and x.get("prix_eur"):
            modele.setdefault(x["devise"], []).append(x["prix_eur"] / x["prix"])
    deja = {(x.get("lien"), x.get("titre"), x.get("debut")) for x in d["offres"]}
    n = 0
    for x in OFFRES:
        if (x["lien"], x["titre"], x["debut"]) in deja:
            continue
        if x["devise"] == "EUR":
            eur = x["prix"]
        else:  # même taux que les offres déjà présentes dans la même devise
            if x["devise"] in BCE:  # devise absente de la base : cours de référence BCE du 30/11/2026
                eur = x["prix"] / BCE[x["devise"]]
            else:
                r = sorted(modele[x["devise"]])
                eur = x["prix"] * r[len(r) // 2]
        x.update(prix_eur=round(eur), prix_releve_eur=round(eur), prix_publie=True, verifie=LU,
                 controle="oui", source="tache 25 regate 30/11/2026")
        d["offres"].append(x)
        n += 1
    # Les vraies formations à la régate déjà dans la base : on pose le drapeau, rien d'autre.
    for x in d["offres"]:
        if (x.get("ecole_slug"), x.get("titre")) in {
                ("oltremare", "Corso Regata"), ("navtikon-sola-jadranja", "Regatni tečaj na regatni jadrnici"),
                ("ultra", "Advanced Regatta Jabuka")}:
            x["regate"] = True
    F.write_text(json.dumps(d, ensure_ascii=False, indent=1 if "\n " in sauve.read_text(encoding="utf-8")[:200] else None),
                 encoding="utf-8")
    print(f"{n} offres ajoutées ; total {len(d['offres'])} ; taux du fichier : {str(taux)[:120]}")


if __name__ == "__main__":
    main()
