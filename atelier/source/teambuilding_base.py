#!/usr/bin/env python3
"""Seule source qui écrit projets/sailingmore/teambuilding.json (relevé des offres de team building à la voile).

Les faits viennent des pages lues et gardées dans tmp_tb/pages/ : un lien sans page lue arrête le script,
et `verifie` est la date de cette lecture. 0 = « non publié sur la page lue » (durée, groupe).
Un prix n'est posé que s'il est affiché pour la formule d'au moins un jour.

    python3 scripts/teambuilding_base.py
"""
import datetime as dt
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
SORTIE = R / "projets/sailingmore/teambuilding.json"

lues = {}
for f in (R / "tmp_tb/pages").glob("*.txt"):
    with f.open(encoding="utf-8", errors="replace") as h:
        u, jour = h.readline().strip(), dt.date.fromtimestamp(f.stat().st_mtime).isoformat()
    lues[u] = min(jour, lues.get(u, jour))  # même adresse gardée deux fois : la première lecture, quel que soit l'ordre

M = "https://morbihan.com/"
H = "https://hirschfeld.de/event/"
HW = "https://www.hirschfeld.de/event/"

offres, ecartees = [], []


def o(cle, prestataire, titre, pays, ville, lien, duree, gmin, gmax, prix=None, devise=None, note=None):
    d = dict(cle=cle, prestataire=prestataire, titre=titre, pays=pays, ville=ville, lien=lien, verifie=lues[lien],
             duree_jours=duree, groupe_min=gmin, groupe_max=gmax, prix_publie=prix is not None)
    if prix is not None:
        d.update(prix=prix, devise=devise)
    if note:
        d["note"] = note
    offres.append(d)


def hors(prestataire, lien, motif):
    ecartees.append(dict(prestataire=prestataire, lien=lien, motif=motif, verifie=lues[lien]))


# France
o("armor-evasion-regate", "Armor Evasion", "Régate d'entreprise en baie de Quiberon", "France", "Ploeren",
  M + "espace-affaires/offres/regate-dentreprise-avec-armor-evasion-ploeren-fr-4634480/", 0, 0, 0,
  note="Page : « à la demi-journée (ou plus) ».")
o("yellow-impact-challenge", "Yellow Impact Sailing", "Challenge voile avec coach à bord", "France", "La Trinité-sur-Mer",
  M + "espace-affaires/offres/challenge-regate-avec-yellow-impact-sailing-la-trinite-sur-mer-fr-4869365", 1, 0, 0,
  note="7 équipiers par bateau plus le coach. Doublon possible avec yellow-impact-regates.")
o("yellow-impact-regates", "Yellow Impact Sailing", "Régates d'entreprises en baie de Quiberon", "France", "La Trinité-sur-Mer",
  M + "espace-affaires/offres/regates-dentreprises-en-baie-de-quiberon-avec-yellow-impact-sailing-la-trinite-sur-mer-fr-4634394/", 1, 12, 200)
o("yellow-impact-seminaire", "Yellow Impact Sailing", "Séminaire responsable à la voile", "France", "La Trinité-sur-Mer",
  M + "espace-affaires/offres/seminaire-responsable-a-la-voile-avec-yellow-impact-sailing-la-trinite-sur-mer-fr-4716415", 1, 0, 0)
o("yellow-impact-lorient", "Yellow Impact Sailing", "Challenge voile à Lorient", "France", "Lorient",
  "https://www.lorientbretagnesudtourisme.fr/fr/fiche/yellow-impact-sailing-lorient_TFOVYELLOW/", 1, 0, 0,
  note="Le tarif affiché (475 €) est une location de voilier, pas ce challenge : non repris.")
o("nautic-sport-mini-raid", "Nautic Sport", "Mini-raid à la voile en petits trimarans", "France", "La Trinité-sur-Mer",
  M + "espace-affaires/offres/mini-raid-a-la-voile-nautic-sport-la-trinite-sur-mer-fr-4634577/", 1, 0, 60)
o("nautic-sport-course-large", "Nautic Sport", "Team building sur un bateau de course au large", "France", "La Trinité-sur-Mer",
  M + "offres/embarquez-a-bord-dun-bateau-de-course-au-large-avec-nautic-sport-la-trinite-sur-mer-fr-4634416", 1, 2, 40,
  note="Demi-journée à 1 jour.")
o("we-acteam-regata", "WE ACTEAM", "Regata de Bleu, régate d'entreprise", "France", "Côte d'Azur (Monaco à Marseille)",
  "https://www.we-acteam.com/?p=7355", 1, 10, 800, note="Demi-journée ou journée.")
o("saint-tropez-regate-catamaran", "Fiche Golfe de Saint-Tropez Tourisme", "Team building : régate en catamaran", "France", "Golfe de Saint-Tropez",
  "https://www.golfe-saint-tropez-information.com/fr/groupes/offres/sorties-en-mer-saint-tropez/regate-en-catamaran-pour-des-sensations-exceptionnelles",
  1, 0, 0, 1400, "EUR", "1 400 € par catamaran, hors repas ; 8 personnes maxi par bateau.")
o("cavalaire-regate-catamaran", "Fiche Côte d'Azur France", "Team building régate en catamaran avec skipper", "France", "Cavalaire-sur-Mer",
  "https://cotedazurfrance.fr/offres/team-building-regate-en-catamaran-cavalaire-sur-mer-fr-5325207/", 1, 8, 40,
  note="Doublon possible avec saint-tropez-regate-catamaran.")
o("funbooker-normandie-cohesion", "Annonce Funbooker (Normandie)", "Initiation voile et paddle, pack 8 h", "France", "Normandie",
  "https://www.funbooker.com/fr/annonce/team-building-sportif-activites-voile-en-normandie-proximite-ile-de-france/voir",
  1, 0, 80, 109, "EUR", "109 € HT par personne (pack 8 h). Voile et paddle mêlés.")
o("team-winds-regates", "Team Winds Méditerranée", "Séminaires et régates d'entreprise", "France", "Marseille",
  "https://www.marseille-tourisme.com/congres/team-winds-mediterranee-marseille-6eme-fr-4261411/", 1, 10, 200,
  note="De la demi-journée à plusieurs jours.")
o("marsail-team-building", "MarSail", "Team building et séminaire à la voile", "France", "Marseille",
  "https://www.marseille-tourisme.com/offres/marsail-marseille-6eme-fr-3382564/", 0, 0, 0)
o("esterel-regate-entreprise", "Fiche Expérience Côte d'Azur", "Régate d'entreprise sur voiliers", "France", "Saint-Raphaël",
  "https://en.experiencecotedazur.com/saint-raphael/product-6a1ffc86d5dd9+esterel-cote-d-azur-service-groupe", 1, 10, 350,
  note="« À partir de 185 € » sans unité ni formule précisées : prix non repris. 10 personnes maxi par voilier.")
o("moorings-seminaires", "The Moorings", "Séminaires et incentives à la voile (page en français)", "Plusieurs pays", "Selon base",
  "https://www.moorings.com/fr/seminaires-et-incentives", 1, 0, 190,
  note="Réseau mondial : vérifier la base européenne et l'équipage avant publication.")

# Royaume-Uni, Irlande
o("sunsail-uk-one-day", "Sunsail", "Corporate sailing, programme d'une journée", "Royaume-Uni", "Portsmouth",
  "https://sunsail.com/uk/corporate", 1, 5, 300, note="Groupes de 5 à 300 : réservable à 6.")
o("tbc-solent-sailing-day", "The Team Building Company", "Corporate Sailing : régate sur le Solent", "Royaume-Uni", "Southampton",
  "https://www.teambuilding.co.uk/Outdoor/corporate-sailing-outdoor-team-building.html", 1, 5, 300, note="3 à 6 heures.")
o("team-tactics-regattas", "Team Tactics", "Corporate sailing regattas", "Royaume-Uni", "Solent",
  "https://www.teamtactics.co.uk/?p=6662", 1, 10, 500)
o("team-tactics-cowes-week", "Team Tactics", "Journée entreprise à la Cowes Week", "Royaume-Uni", "Cowes",
  "https://www.teamtactics.co.uk/?p=1263", 0, 0, 0, note="Accueil d'entreprise : part d'équipage actif à confirmer.")
o("andrew-simpson-corporate-day", "Andrew Simpson Centres", "Journée entreprise sur mesure", "Royaume-Uni", "Plusieurs centres",
  "https://andrewsimpsoncentres.org/courses-activities/corporate-bookings/", 1, 6, 0, 1000, "GBP",
  "1 000 £ la journée pour un groupe jusqu'à 12 ; plus grands groupes sur demande. Activités autres que la voile aussi proposées.")
o("venturesail-corporate", "VentureSail", "Corporate sailing, de la sortie à la journée au week-end", "Royaume-Uni", "Devon et Cornouailles",
  "https://venturesailholidays.com/?p=12873", 1, 0, 0, note="Intermédiaire : plusieurs voiliers, certains hors Europe à filtrer.")

# Allemagne
o("hirschfeld-team-and-sail", "Hirschfeld (portail)", "Team and Sail, journée sur la Baltique", "Allemagne", "Warnemünde",
  H + "0514413-team-and-sail-segelevent-auf-der-ostsee/", 1, 0, 0, note="Tarif de base non affiché ; seuls les suppléments le sont.")
o("hirschfeld-flotte-regatta", "Hirschfeld (portail)", "Segeln in der Flotte mit Regatta", "Allemagne", "Warnemünde",
  HW + "0516593-teamevent-segeltoern/", 1, 0, 110, note="3 à 8 heures, sur demande.")
o("hirschfeld-katamaran-poel", "Hirschfeld (portail)", "Katamaran-Segeln avec skipper", "Allemagne", "Timmendorf (île de Poel)",
  H + "0052415-katamaran-segeln-auf-der-ostsee-mit-skipper/", 1, 0, 50, note="Jusqu'à 7 h ; comprend aussi du paddle.")
o("hirschfeld-hambourg-alster", "Hirschfeld (portail)", "Segeln Alster, teamevent", "Allemagne", "Hambourg",
  HW + "0510412-segeln-auf-elbealster-mitten-in-hamburg/", 1, 0, 130,
  note="2,5 à 8 h. Tarif affiché pour la formule 4 h, pas pour la journée : non repris.")
o("hirschfeld-hambourg-elbe", "Hirschfeld (portail)", "Segeltörn teambuilding et coaching sur l'Elbe", "Allemagne", "Hambourg",
  HW + "0510697-segeltoern-in-hamburg-teamevent-elbe/", 1, 2, 12,
  note="Durée maxi 8 h. Tarif affiché pour 4 h : non repris.")
o("hirschfeld-speedsailing-rostock", "Hirschfeld (portail)", "Speedsailing sur Volvo Ocean Racer", "Allemagne", "Rostock",
  H + "0023526-speedsailing-match-race/", 3, 0, 36, note="Durée affichée 3 jours ; le déroulé décrit une journée, à confirmer.")
o("hirschfeld-dream-team-1j", "Hirschfeld (portail)", "Segeln = Teamtraining, Build your Dream-Team", "Allemagne", "Divers sites",
  HW + "0038897-segeln-teamtraining-build-your-dream-team/", 1, 0, 0, 200, "EUR",
  "200 € TTC par personne, option « Gesamt-Deutschland ».")
o("hirschfeld-dream-team-2j", "Hirschfeld (portail)", "Build your Dream-Team : incentive et teamtraining", "Allemagne", "Schleswig-Holstein",
  HW + "0015082-build-your-dream-team-incentiveteamtraining/", 2, 0, 0)
o("hirschfeld-incentives-maritimes", "Hirschfeld (portail)", "Maritime Incentives & Events", "Allemagne", "Schleswig-Holstein",
  H + "0012406-maritime-incentives-events/", 2, 2, 1000, 980, "EUR", "À partir de 980 € TTC par personne (Schleswig-Holstein).")
o("hirschfeld-incentive-travemunde", "Hirschfeld (portail)", "Incentive sur la Baltique avec coupe d'entreprise", "Allemagne", "Travemünde",
  HW + "0504074-incentive-auf-der-ostsee/", 2, 50, 149, 695, "EUR",
  "À partir de 695 € TTC par personne (tranche 125-149), hôtel compris ; 865 € pour 50-74.")
o("hirschfeld-teambuilding-maritim", "Hirschfeld (portail)", "Teambuilding maritim, flottes variables", "Allemagne", "Divers sites",
  HW + "0510598-teambuilding-maritim-build-your-dream-team/", 0, 0, 250)
o("boat-office-wannsee", "Boat Office", "Journée à bord d'une yacht avec skipper, formule Basic", "Allemagne", "Berlin",
  "https://www.berlin.de/tickets/freizeit/boat-office-ff888973-11aa-4073-a97c-a05cd68b15ac/", 1, 0, 8, 980, "EUR",
  "980 € HT par bateau, 6 h. Part de voile active à confirmer.")
o("vsaw-sailnow", "VSaW, Verein Seglerhaus am Wannsee", "SailNow! teamevent à la voile", "Allemagne", "Berlin",
  "https://www.vsaw.de/sailnow", 0, 4, 30, note="La page donne plusieurs formats (4-30, 12-25 personnes).")
o("meet-live-teambuilding", "meet-live", "Teambuilding under sail", "Allemagne", "Divers plans d'eau",
  "https://meet-live.de/blog/eng/teambuilding-under-sail", 1, 0, 0, note="Intermédiaire ; demi-journée ou journée.")

# Pays-Bas, Belgique
o("noordvaarder-company-tour", "Zeilklipper Noordvaarder", "Company tour : teambuilding et voile", "Pays-Bas", "Harlingen",
  "https://zeilklippernoordvaarder.nl/en/zeilreizen/company-tour-teambuilding-sailing/", 1, 0, 0, note="Journée ou week-end.")
o("friese-vloot-company", "De Friese Vloot", "Sortie d'entreprise à la voile", "Pays-Bas", "Harlingen et autres ports",
  "https://www.friesevloot.nl/en/sailing-tours/group-tours/company-outing-sailing/", 1, 0, 0)
o("naupar-teambuilding", "NAUPAR", "Teambuilding à la voile sur voiliers traditionnels", "Pays-Bas", "IJsselmeer",
  "https://www.naupar.com/teambuilding/", 0, 0, 0)
o("b-ceed-ijsselmeer", "b-ceed", "Company outing : voile sur l'IJsselmeer", "Pays-Bas", "IJsselmeer",
  "https://b-ceed.de/en/company-outing/segeln-ijsselmeer/", 1, 10, 0, 280, "EUR",
  "280 € HT par personne dès 10 ; 210 € dès 60. Durée « à partir de 4 h », d'un jour.")
o("funkey-north-sea", "Funkey", "Sortie en mer du Nord, formule journée", "Belgique", "Nieuport",
  "https://funkey.be/en-BE/activity/sailing-trip-on-the-north-sea-a-day-full-of-relaxation-and-adventure", 1, 0, 100, 160, "EUR",
  "160 € HT par personne (8 h), base 20 participants ; régate sur devis.")

# Italie, Espagne
o("fraglia-vela-malcesine", "Fraglia Vela Malcesine", "Team building et incentive à la voile", "Italie", "Malcesine (lac de Garde)",
  "https://fragliavela.org/en/activities-fraglia-vela-malcesine/team-building-incentive-barca-a-vela-lago-di-garda", 1, 0, 30)
o("yci-team-building", "Yacht Club Italiano", "Team Building and Sailing Experience", "Italie", "Gênes",
  "https://www.yachtclubitaliano.it/en/team-building-barca-a-vela", 0, 0, 0, note="Durée non lue sur la page.")
o("bebluesailing-events", "BeBlue", "Team building et régates, un ou plusieurs jours", "Italie", "La Spezia",
  "https://bebluesailing.com/en/sailing-tours/events", 1, 0, 0,
  note="Les montants de la page sont des offres de location : non repris.")
o("nautiq-barcelona", "Nautiq Barcelona", "Team building à la voile avec skipper", "Espagne", "Barcelone",
  "https://femturisme.cat/es/establecimientos/nautiq-barcelona", 0, 10, 120)
o("cn-arenal-team-building", "Club Nàutic S'Arenal", "Team building à la voile", "Espagne", "S'Arenal (Majorque)",
  "https://cnarenal.com/en/default/school/course/text/team-building", 0, 0, 0)
o("euskadi-regatas-grupos", "Turismo Vasco", "Regatas para grupos en Euskadi", "Espagne", "Côte basque",
  "https://turismovasco.com/pais-vasco/regatas-para-grupos-en-euskadi/", 0, 0, 0,
  note="La page dit « plus de 50 personnes » possibles ; agence intermédiaire.")

# Croatie, Grèce
o("ultra-sailing-regatta", "Ultra Sailing", "Team building et régate sur flotte monotype", "Croatie", "Split et autres bases",
  "https://ultra-sailing.hr/school-team-building-programme/", 1, 0, 0, note="Régate d'un jour ou de 3 jours.")
o("cyc-team-building-regattas", "Croatia Yachting Charter", "Team building regattas", "Croatie", "Split",
  "https://www.croatia-yachting-charter.com/en/services/team-building-regattas", 2, 0, 0,
  note="Week-end ou semaine ; seul le week-end entre dans le périmètre.")
o("croatiayachts-regatta", "CroatiaYachts.com", "Regatta charter, team building d'entreprise", "Croatie", "Split",
  "https://croatiayachts.com/en/services/regatta-charter", 3, 0, 0, note="Exemple d'itinéraire de 3 jours ; encadrement à confirmer.")
o("navigare-bricks-event", "Navigare Yachting", "Bricks Event Sailing Concepts, événement d'entreprise sur catamaran", "Croatie", "Croatie ou Grèce (bases Navigare)",
  "https://navigare-yachting.com/en/blog/yacht-charter-services/bricks-event-sailing-concepts", 0, 0, 0,
  note="Article de 2019 : forfait de base avec options, équipage skipper et hôtesse ; seuls des suppléments sont chiffrés (skipper 69 EUR/jour, régate d'annexes 15 EUR par personne) : aucun prix repris.")
o("saltymiles-corporate", "Salty Miles", "One-day training et régates d'entreprise", "Croatie", "Adriatique",
  "https://saltymiles.com/en/corporate-events", 1, 0, 0)
o("sail-la-vie-challenge", "Sail la Vie", "Team Building Challenge", "Grèce", "Plusieurs bases",
  "https://sail-la-vie.com/sailing-events-greece/business-sailing-events/team-building-challenge", 1, 0, 0,
  note="Demi-journée, journée, week-end ; 5 à 8 personnes par bateau.")

# Nord et Est
o("seilnorge-company-trips", "SeilNorge", "Company trips à la voile", "Norvège", "Oslofjord",
  "https://seilnorge.no/b2b", 1, 10, 0, note="1 à 4 jours ; page : « 10-120+ participants », sans plafond.")
o("sandhamn-sailing", "Sandhamn Seglarhotell", "Sailing team building dans l'archipel", "Suède", "Sandhamn",
  "https://www.sandhamn.com/en/aktiviteter/segling", 1, 0, 0, note="12 participants maxi par bateau.")
o("out-vaxholm", "Out Seglingsevenemang", "Événements à la voile pour entreprises dans l'archipel", "Suède", "Vaxholm",
  "https://destinationvaxholm.se/en/out-seglingsevenemang", 0, 0, 0,
  note="Page : voiliers de 50 pieds, 12 invités maxi par bateau, skipper à bord. Ni durée ni prix.")
o("match-race-denmark", "Match Racing Denmark", "Événements de match racing", "Danemark", "Middelfart",
  "https://www.visitdenmark.com/denmark/plan-your-trip/match-racing-denmark-gdk1110079", 0, 0, 0)
o("premium-yachting-tricity", "Premium Yachting", "Sorties et intégration d'entreprise à la voile", "Pologne", "Gdańsk",
  "https://pomorskie-prestige.eu/?p=14124", 0, 0, 120, note="Source : article de présentation, à confirmer chez le prestataire.")

# Ajouts du 02/12 (tâche 14)
o("justperfect-team-strengthening", "Just Perfect", "Team building à la voile : cohésion d'équipe", "Croatie", "Adriatique",
  "https://justperfect-sailing.com/en/teambuilding.html", 2, 0, 0, note="2 à 3 jours ou sur accord.")
o("justperfect-energy-boost", "Just Perfect", "Team building à la voile : action et régates", "Croatie", "Adriatique",
  "https://justperfect-sailing.com/en/teambuilding.html", 2, 0, 0, note="2 à 3 jours ou sur accord.")
o("zadar-regatta-day", "Fiche Office de tourisme de la région de Zadar", "Journée régate en équipe au départ de Zadar", "Croatie", "Zadar",
  "https://www.zadar.hr/en/experience/meetings-events/incentive-ideas/sailing-regatta-a-day-of-team-thrills-and-costal-vibes",
  1, 0, 0, note="Fiche d'idée incentive : prestataire non nommé.")
o("navtik-kanal-regate", "Navtik Kanal", "Régates de team building", "Slovénie", "Izola",
  "https://www.portoroz.si/en/what-to-do/water-sports/sailing/obj/59767-navtik-kanal/", 0, 0, 150,
  note="Le tarif de 780 € affiché concerne une sortie découverte : non repris.")
o("sailingcenter-tegernsee", "Sailingcenter Tegernsee", "Sail and team : initiation et régate en voiliers monotypes", "Allemagne", "Tegernsee",
  "https://www.tegernsee.com/en/a-sail-team-incentive", 1, 3, 0, note="Jusqu'à 3 h ou journée ; 5 par bateau.")
o("traunsee-abenteuer-segeln", "Segelcharter Traunsee Abenteuer Segeln", "Sortie d'entreprise à la voile sur le Traunsee", "Autriche", "Gmunden",
  "https://www.salzkammergut.at/oesterreich-poi/detail/430003247/segelcharter-traunsee-abenteuer-segeln.html",
  1, 0, 0, note="Journée ou demi-journée ; 8 personnes maxi par bateau.")
o("seafarer-corporate", "Seafarer", "Journée team building ou régate d'entreprise", "Grèce", "Plusieurs bases",
  "https://www.seafarer.gr/corporate-yacht-charters/", 1, 0, 0, note="Jour, week-end ou semaine ; d'un bateau à 20 en régate.")

# Ajouts de la tâche 13 (03/12/2026)
o("mistral-evasion-bandol", "Mistral Evasion Events", "Séminaire en mer et régate d'équipe", "France", "Bandol",
  "https://www.bandoltourisme.fr/en/activities/Mistral-Evasion-Events/", 1, 0, 0, note="Journée ou demi-journée ; équipages de 8 à 10 par voilier.")
o("queenmary-keelboat-team-day", "Queen Mary Sailing Club", "Journée team building sur quillards", "Royaume-Uni", "Réservoir Queen Mary",
  "https://www.queenmary.org.uk/keelboat/corporate-keelboat-days/", 1, 0, 24, 120, "GBP", "120 £ par personne la journée, 24 maxi ; prix soumis à la TVA.")
o("queenmary-keelboat-race-day", "Queen Mary Sailing Club", "Journée régate sur quillards", "Royaume-Uni", "Réservoir Queen Mary",
  "https://www.queenmary.org.uk/keelboat/corporate-keelboat-days/", 1, 0, 24, 100, "GBP", "100 £ par personne la journée, 24 maxi ; prix soumis à la TVA.")
o("baltimore-corporate-day", "Baltimore Yacht Charters", "Sortie d'entreprise d'une journée en West Cork", "Irlande", "Baltimore",
  "https://www.discoverireland.ie/cork/baltimore-yacht-charters", 1, 0, 24, note="Fiche Discover Ireland ; « corporate day cruise for up to 24 people ».")
o("carpe-diem-sailing", "Carpe Diem Sailing", "Journée team building et régate d'entreprise", "Pays-Bas", "Près d'Amsterdam",
  "https://1dagzeilen.nl/en/corporate-event-team-building", 1, 0, 100, note="Page : port d'attache à 15 km d'Amsterdam ; plus grand navire 100 passagers.")
o("secret-adriatic-corporate", "Secret Adriatic", "Voile d'entreprise et team building, 3 ou 7 jours", "Croatie", "Plusieurs bases",
  "https://secret-adriatic.com/corporate-sailing-and-team-building-in-croatia", 3, 0, 0, note="Programmes de 3 et 7 jours.")
o("seilnorge-oslofjord-3j", "SeilNorge", "Trois jours en équipe dans l'Oslofjord", "Norvège", "Oslo",
  "https://seilnorge.no/oslofjorden-b2b/", 3, 0, 0, note="Programme distinct de la page générale seilnorge.no/b2b.")
o("tallinn-bay-regatta", "Fiche Estonian Convention Bureau", "Régate d'équipe dans la baie de Tallinn", "Estonie", "Tallinn",
  "https://www.ecb.ee/?p=1167", 0, 0, 0, note="Prestataire non nommé ; durée non chiffrée.")
o("tallinn-kopli-hands-on", "Fiche Estonian Convention Bureau (Kopli)", "Prise en main de quillards en équipe", "Estonie", "Tallinn",
  "https://www.ecb.ee/programm/hands-on-sailing-experience", 0, 0, 0, note="Baie de Kopli, BluSail 24 ; durée non publiée.")
o("palmayachts-team-building", "Palmayachts", "Régates et team building à la voile", "Portugal", "Lisbonne",
  "https://visitlisboa.com/en/places/palmayachts", 0, 0, 0, note="Fiche Visit Lisboa ; durée non publiée.")

# Seconde passe du 03/12/2026 (tâche 13)
UT = "https://media.ucpa.com/image/upload/v1727192654/PRODUCTION-GRAPHIQUE/WEB/Brochure-Croisieres-Teambuilding-Toulon.pdf"
UB = "https://media.ucpa.com/image/upload/v1727192478/PRODUCTION-GRAPHIQUE/WEB/Brochure-Team-Building-Croisieres-bretagne.pdf"
o("ucpa-toulon-decouverte", "UCPA Croisières", "Croisière d'équipe, navigation découverte", "France", "Toulon", UT, 1, 0, 0, 1145, "EUR",
  "Brochure, tarifs au 1er octobre 2024 : journée complète 1 145 €, 7 personnes maxi par bateau.")
o("ucpa-toulon-regate", "UCPA Croisières", "Challenge voile en mode régate", "France", "Toulon", UT, 1, 0, 0, 1145, "EUR",
  "Brochure, tarifs au 1er octobre 2024 : même tarif journée que la formule découverte.")
o("ucpa-lorient-decouverte", "UCPA Croisières", "Croisière d'équipe, navigation découverte", "France", "Lorient", UB, 1, 0, 0,
  note="Brochure 2024 : 945 € la journée, unité (bateau ou groupe) non écrite : prix non repris.")
o("ucpa-lorient-regate", "UCPA Croisières", "Challenge voile en mode régate", "France", "Lorient", UB, 1, 0, 0,
  note="Brochure 2024 : 945 € la journée, unité (bateau ou groupe) non écrite : prix non repris.")
o("sensation-ocean-entreprises", "Sensation Océan", "Séminaires et team building sur voiliers de course", "France", "Lorient",
  "https://www.sensationocean.com/", 0, 0, 0, note="Durée non publiée sur la page lue.")
o("active-road-calanques", "Active Road (agence)", "Séminaire à la voile dans les Calanques, à la journée", "France", "Marseille",
  "https://active-road.com/en/corporate-incentive/relaxation-cohesion/seminary-escape-boat-calanques", 1, 10, 150,
  note="Journée sur devis ; le montant « à partir de 105 € » accompagne la demi-journée : non repris.")
o("arthaud-team-building", "Arthaud Yachting", "Team building à bord sur la Côte d'Azur", "France", "Côte d'Azur",
  "https://www.arthaudyachting.com/?p=24941", 1, 0, 0, note="Les montants de la page sont des locations de yacht : non repris.")
o("southampton-uni-skippered-day", "University of Southampton", "Journée en voilier avec skipper sur le Solent", "Royaume-Uni", "Southampton",
  "https://www.southampton.ac.uk/sport/watersports-courses/yachting/charters", 1, 0, 8, 700, "GBP",
  "700 £ le bateau (tarif public), 9 h 30 à 16 h 30, 8 clients maxi ; amarrage en escale non compris.")
o("barcelona-life-regatta-day", "Barcelona Life", "Régate d'équipe à Barcelone, journée sur devis", "Espagne", "Barcelone",
  "https://barcelona-life.com/sailing-regatta", 1, 8, 400, note="Les 118 € HT affichés sont ceux de la demi-journée : non repris.")
o("business-yachtclub-barcelona", "Business Yacht Club (portail Hirschfeld)", "Régates et événements d'équipe à la voile", "Espagne", "Barcelone",
  "https://www.hirschfeld.de/event/0527390-business-yachtclub/", 0, 0, 0)
o("sailteam-altea-regatas", "SailTeam Altea (fiche Yumping)", "Régates sur mesure pour entreprises", "Espagne", "Alicante",
  "https://www.yumping.com/vela/sailteam-altea--e19730747", 0, 0, 0)
o("sailway-vigo-team-building", "Sailway (fiche Yumping)", "Team building et apprentissage par la voile", "Espagne", "Vigo",
  "https://www.yumping.com/deportes-acuaticos/sailway--e16997", 0, 0, 0)
o("altavela-sada-entreprises", "Altavela (fiche Yumping)", "Team building et incentives, école de voile", "Espagne", "Sada",
  "https://www.yumping.com/deportes-acuaticos/altavela--e5183", 0, 0, 0)
o("navegavela-team-building", "Navegavela (fiche Yumping)", "Team building sur voilier entre collègues", "Espagne", "Saint-Sébastien",
  "https://www.yumping.com/deportes-acuaticos/navegavela--e13564", 0, 0, 0)
o("coolsailing-bcn-team-building", "Cool Sailing BCN", "Team building à la voile à Barcelone", "Espagne", "Barcelone",
  "https://coolsailingbcn.com/?p=8343", 0, 0, 0, note="Durée de l'offre d'équipe non publiée : les tarifs de la page ne sont pas repris.")
o("yumping-stintino-catamaran", "Fiche Yumping (Stintino)", "Team building en catamaran en Sardaigne", "Italie", "Stintino",
  "https://www.yumping.com/en/deals/boat-rental/sardegna-sassari/team-meeting-on-the-catamaran-in-sardinia--o13048",
  1, 2, 8, 800, "EUR", "« From 800 € by activity », journée entière ; des frais restent en sus (voir la page).")
o("gkss-corporate-events", "GKSS", "Événements à la voile pour entreprises", "Suède", "Göteborg",
  "https://gkss.se/en/corporate", 0, 0, 0, note="Långedrag, Marstrand ou côte ouest.")
o("zurich-skylla-segel-event", "Upwind-Sailing (fiche Zürich Tourisme)", "Sortie entre collègues sur un voilier ancien", "Suisse", "Zurich",
  "https://www.zuerich.com/de/node/2598", 0, 0, 0, note="Distinct de la fiche « Regattafeeling » (3 h) écartée.")

# Troisième passe du 03/12/2026 (tâche 13)
o("britannia-solent-team-day", "Britannia Sailing Events", "Journée de voile en équipe sur le Solent", "Royaume-Uni", "Port Hamble",
  "https://www.britanniaevents.co.uk/", 1, 0, 0, note="Base à Port Hamble Marina ; aucun prix repris.")
o("happysailing-teambuilding", "Happy Sailing", "Sortie d'équipe et match race sur l'IJsselmeer", "Pays-Bas", "IJsselmeer",
  "https://www.happysailing.nl/bedrijfsuitje", 1, 2, 75, note="Journée ou après-midi ; Enkhuizen, Medemblik, Hoorn.")
o("west-avel-remotivation", "West Avel", "Journée de remotivation d'équipe en voilier traditionnel", "France", "Auray",
  "https://morbihan.com/espace-affaires/offres/journee-de-remotivation-dequipes-en-voilier-traditionnel-avec-west-avel-auray-fr-4634547/", 1, 0, 100, note="10 h à 17 h ; capacité selon le navire affrété.")
o("voiliers-trad-morbihan", "Voiliers Traditionnels du Morbihan", "Sorties d'entreprise en voiliers traditionnels", "France", "Golfe du Morbihan",
  "https://morbihan.com/espace-affaires/offres/voiliers-traditionnels-du-morbihan-camors-fr-6253016/", 0, 30, 140, note="Durée non publiée.")
o("hirschfeld-admirals-cup-palma", "Hirschfeld (portail)", "Admirals Cup : régate d'équipe à Majorque", "Espagne", "Palma de Majorque",
  "https://www.hirschfeld.de/event/0011644-mallorca-admirals-cup/", 1, 0, 0, note="8 h ; prix de la régate non lu (les 549 € sont un supplément de 3 jours) : non repris.")
o("hirschfeld-charter-sail-rostock", "Charter & Sail (portail Hirschfeld)", "Événements d'entreprise en voilier et catamaran sur la Baltique", "Allemagne", "Rostock",
  "https://www.hirschfeld.de/event/0527337-charter-sail-ug/", 1, 0, 100, note="Sorties d'un ou plusieurs jours ; jusqu'à 100 personnes.")
o("nautika-regate-klaipeda", "Nautika", "Régate d'entreprise à Klaipėda", "Lituanie", "Klaipėda",
  "https://nautika.lt/en/Events/", 0, 0, 0, note="Huit personnes par bateau ; de mai à novembre ; durée non publiée.")
o("bonusevents-regate-klaipeda", "Bonus Events", "Régate de voiliers en équipe en Lituanie", "Lituanie", "Klaipėda",
  "https://bonusevents.lt/en/yachts-regatta/", 0, 10, 60, note="Huit personnes par bateau ; de mai à novembre ; durée non publiée.")
o("chartermne-regate-entreprise", "Charter MNE", "Régate d'entreprise au Monténégro", "Monténégro", "Tivat",
  "https://chartermne.com/why-regattas-are-the-perfect-outdoor-activity-for-corporate-teams/", 1, 0, 0, note="Article du prestataire : « one-day events and multi-day corporate retreats » ; les tarifs de location ne sont pas repris.")
o("sailing-challenge-italie", "Sailing Challenge", "Régates d'entreprise le long des côtes et des lacs italiens", "Italie", "Plusieurs bases",
  "https://www.sailingchallenge.it/en/corporate-events-in-italy/", 1, 0, 0, note="Formats de 2-3 heures à 2 jours ; journée complète citée.")
o("nuquest-nieuwpoort", "Nuquest Events (fiche eventplanner)", "Incentive et team building à la voile à Nieuport", "Belgique", "Nieuport",
  "https://eventplanner.co.uk/directory/2003_nuquest-events-sail-boat-team-building.html", 0, 0, 0, note="Fiche d'annuaire ; durée non publiée.")

# Quatrième passe du 03/12/2026 (tâche 13)
o("hirschfeld-greubel-yachtsport", "Greubel Yachtsport (portail Hirschfeld)", "Sorties d'équipe à la voile en mer Baltique", "Allemagne", "Mer Baltique",
  "https://www.hirschfeld.de/event/0527022-greubel-yachtsport-gmbh/", 0, 0, 0, note="Fiche de prestataire sur portail : ni durée ni taille de groupe publiées.")
o("hirschfeld-elbe-toerns-exclusifs", "Elbsegelei (portail Hirschfeld)", "Sortie privative à la voile sur l'Elbe", "Allemagne", "Hambourg",
  "https://www.hirschfeld.de/event/0510695-2-6-std-segeltoerns-auf-der-elbe-in-hamburg/", 1, 0, 12, note="2 à 6 h, jusqu'à 12 personnes ; montants affichés sans durée certaine : non repris.")
o("hirschfeld-hollande-journee", "Hirschfeld (portail)", "Sortie d'entreprise d'une journée sur l'IJsselmeer", "Pays-Bas", "IJsselmeer",
  "https://hirschfeld.de/event/0510621-segeln-in-holland-tagestoern/", 1, 0, 0, note="10 h à 17 h, repas à bord.")
o("noordvaarder-journee-wadden", "Zeilklipper Noordvaarder", "Journée à la voile entre collègues sur la mer des Wadden", "Pays-Bas", "Harlingen",
  "https://zeilklippernoordvaarder.nl/en/zeilreizen/day-out-sailing-with-colleagues/", 1, 0, 0, note="Programme à la journée ; deux navires.")
o("tsc-sortie-entreprise", "t-s-c", "Sortie d'entreprise sur voilier traditionnel", "Plusieurs pays", "Baltique et IJsselmeer",
  "https://www.t-s-c.de/en/groups/company-outing-incentive/", 1, 0, 0, note="Demi-journée, journée de 7 h ou plusieurs jours.")
o("zeilcharters-umoja", "Zeilcharters (fiche eventplanner)", "Journée en clipper Umoja pour les groupes", "Pays-Bas", "IJsselmeer",
  "https://eventplanner.co.uk/directory/4240_zeilcharters.html", 1, 35, 175, note="Fiche d'annuaire ; sorties à la journée.")
o("tegernsee-cotres", "Sailingcenter (fiche Tegernsee)", "Sortie en cotres à deux mâts sur le Tegernsee", "Allemagne", "Tegernsee",
  "https://www.tegernsee.com/en/a-cutter-tour-incentive", 1, 5, 40, note="Jusqu'à 3 h ou journée complète ; deux bateaux.")
o("mrcyb-cap-commun", "Monte Real Club de Yates", "Atelier d'entreprise d'une journée lié à la voile", "Espagne", "Baiona",
  "https://mrcyb.es/en/?p=74526", 1, 0, 0, note="Atelier d'un jour avec activité de navigation.")
o("flytosea-atelier-3j", "FlytoSea", "Atelier de cohésion de trois jours en voilier", "France", "Toulouse",
  "https://flytosea-sailing-2023-01-15.odoo.com/en_GB/en-savoir-plus-eventr", 3, 4, 8, note="Toulouse est la base de l'organisateur ; le port d'embarquement n'est pas publié sur la page lue.")
o("nautic-sport-trimaran-flo", "Nautic Sport", "Séminaire à bord du trimaran Flo", "France", "La Trinité-sur-Mer",
  "https://morbihan.com/espace-affaires/offres/embarquez-pour-une-aventure-unique-a-bord-du-trimaran-flo-avec-nautic-sport-la-trinite-sur-mer-fr-5273477", 1, 0, 50, note="Journée ou demi-journée ; avril à octobre.")
o("yumping-valence-voile-8h", "Annonce Yumping (Real Club Náutico)", "Sortie à la voile et atelier biodiversité, 8 h", "Espagne", "Valence",
  "https://www.yumping.com/ofertas/vela/valencia/paseo-en-vela-y-taller-biodiversidad-valencia-8-h--o65807", 1, 4, 100, 145, "EUR", note="« desde 145 € por persona » ; 9 h à 17 h.")
o("interlaken-thoune-charter", "Fiche Interlaken Tourisme", "Sortie d'entreprise avec skipper sur le lac de Thoune", "Suisse", "Lac de Thoune",
  "https://www.interlaken.swiss/en/experiences/lakes-waterfalls/water-activities/sailing", 0, 0, 0, note="Yacht de course de 40 pieds ou voilier centenaire ; prestataire non nommé dans l'extrait lu.")
o("tallship-company-sortie", "Tallship Company", "Journée d'entreprise sur grand voilier", "Pays-Bas", "Franeker",
  "https://tallship-company.com/en/events-en-company-outings", 1, 0, 140, note="Jusqu'à 140 personnes ; Franeker est le bureau, le port varie.")

# Cinquième passe du 03/12/2026 (tâche 13)
o("malta-sailing-experiences-regate", "Malta Sailing Experiences", "Course d'équipe sur voiliers identiques à Malte", "Malte", "Malte et Gozo",
  "https://maltasailing.squarespace.com", 0, 0, 0, note="Page : course sur voiliers identiques de 48 pieds, repas au mouillage ; durée non chiffrée.")
o("odpluj-team-building", "École de voile ODPLUJ (article In Your Pocket)", "Une journée d'équipe aux manœuvres d'un voilier", "Slovénie", "Lieu non publié",
  "https://www.inyourpocket.com/slovenia/ljubljana-slovenscina/articles/team-building-na-jadrnici-ko-ekipa-postane-posadka", 1, 0, 0, note="Article en slovène présentant le programme de l'école ; port non publié.")
o("wi-yachts-corporate-regatta", "WI Yachts", "Régate d'entreprise avec skippers professionnels", "Plusieurs pays", "Plusieurs bases",
  "https://www.wiyachts.com/en/corporate.html", 1, 10, 0, note="Page : à partir de 10 personnes, un ou plusieurs jours, un ou plusieurs bateaux.")
o("croatiayachts-corporate-3j", "CroatiaYachts.com", "Trois jours d'équipe en voilier au départ de Split", "Croatie", "Split",
  "https://croatiayachts.com/en/services/corporate-sailing-and-team-building", 3, 0, 0, note="Itinéraire d'exemple Split, Brač, Hvar ; page distincte de l'offre « regatta charter ».")
o("edinburgh-boat-charters-corporate", "Edinburgh Boat Charters (fiche PlaySport)", "Affrètement à la voile pour équipes en Écosse", "Royaume-Uni", "Plusieurs bases",
  "https://playsport.com/edinburghboatchartersltd_ag_6d5aec37", 0, 0, 0, note="Fiche d'annuaire : côtes est et ouest de l'Écosse ; ni durée ni taille de groupe pour l'offre privée.")
o("indomptable-journee-auray", "Voilier L'Indomptable (fiche Morbihan Tourisme)", "Journée d'initiation à la voile traditionnelle en groupe", "France", "Auray",
  "https://morbihan.com/a-voir-a-faire/activites-et-loisirs/voilier-lindomptable-auray-fr-4403165/", 1, 5, 13, note="Fiche : activité comité d'entreprise citée ; Pâques à la Toussaint.")
o("scarlett-regate-costa-brava", "Scarlett Entertainment (agence)", "Régate d'équipe sur la Costa Brava", "Espagne", "Costa Brava",
  "https://scarlettentertainment.com/acts/sailing-regatta-costa-brava", 0, 10, 200, note="Équipes de 5 à 9 par bateau ; durée non publiée.")
o("quicksail-valencia-regate", "Quicksail (fiche Valencia Convention Bureau)", "Régate de team building à Valence", "Espagne", "Valence",
  "https://www.valenciaconventionbureau.com/en/organize-your-event/tourist-services/quicksail", 0, 15, 400, note="Groupes de 15 à 400 ; durée non publiée.")
o("mrcyb-regata-experience", "Monte Real Club de Yates", "Journée régate d'entreprise à Baiona", "Espagne", "Baiona",
  "https://www.mrcyb.es/en/?p=74528", 1, 0, 0, note="Formule journée complète ; distincte de l'atelier mrcyb-cap-commun.")

# Sixième passe du 03/12/2026 (tâche 13)
o("ok5-helsinki-journee", "OK5 (Helsinki Sailing)", "Journée d'équipe : voile en course et coaching à Helsinki", "Finlande", "Helsinki",
  "https://helsinkisailing.com/wp-content/uploads/2024/04/OK5-sailing_eng.pdf", 1, 8, 12, note="Brochure du 22/04/2024 : de 10 h à 17 h ou de 12 h à 19 h, deux voiliers.")
o("ksss-eventsegling", "KSSS (Royal Swedish Yacht Club)", "Événement à la voile en J70 avec régate finale", "Suède", "Saltsjöbaden",
  "https://KSSS.se/contentassets/38a6ea5c7da14ac6865be2281882b663/eventsegling.pdf", 1, 8, 48, note="« Från 1595 kr » avec un format dès 2 heures : montant non repris.")
o("ntnui-seiling-entreprises", "NTNUI Seiling", "Journée de voile pour entreprises sur le fjord", "Norvège", "Trondheim",
  "https://seiling.ntnui.no/?p=2181", 1, 0, 0)
o("hirschfeld-yachtcharter-kiel", "Yachtcharter Kiel (portail Hirschfeld)", "Sorties d'équipe à la journée en mer Baltique", "Allemagne", "Kiel",
  HW + "0527583-yachtcharter-kiel/pdf/druck.pdf", 1, 0, 0, note="Fiche prestataire : sorties d'une journée à la semaine.")
o("terra-incognita-lisbonne", "Terra Incógnita (fiche Visit Lisboa)", "Team building et compétition à la voile à Lisbonne", "Portugal", "Lisbonne",
  "https://www.visitlisboa.com/es/sitios/terra-incognita-centro-nautico", 0, 0, 0)
o("pacifico-cruises-regate", "Pacífico Cruises (fiche Turismo de Lisboa)", "Régate de team building sur le Tage", "Portugal", "Lisbonne",
  "https://www.visitlisboa.com/pt-pt/sobre-o-turismo-de-lisboa/associados/pacifico-cruises", 0, 0, 0)
o("itacadventure-regates", "Itacadventure (fiche Yumping)", "Régates d'entreprise en duel ou en flotte", "Espagne", "Barcelone",
  "https://www.yumping.com/deportes-acuaticos/itacadventure--e12889", 0, 0, 0)
o("phoenix-balaton-journee", "Voilier Phoenix (fiche Programturizmus)", "Journée de team building à la voile sur le Balaton", "Hongrie", "Balatonboglár",
  "https://www.programturizmus.hu/ajanlat-egy-napos-csapatepito.html", 1, 0, 0, note="Fiche en hongrois, dates 2027.")
o("vela-club-venezia-entreprises", "Vela Club Venezia (fiche Emagister)", "Cours, croisières et régates d'entreprise, deux jours ou plus", "Italie", "Venise",
  "https://www.emagister.it/corsi_vela_club_venezia-ef46503.htm", 2, 0, 0, note="En Italie et à l'étranger.")
o("team-yachting-saint-raphael", "Team Yachting (fiche Côte d'Azur France)", "Régate d'entreprise et croisière à la journée", "France", "Saint-Raphaël",
  "https://cotedazurfrance.fr/offres/team-yachting-saint-raphael-fr-2996744/", 1, 0, 150)
o("company-sailing-brouwershaven", "Company Sailing", "Sorties d'entreprise et team building à la voile en Zélande", "Pays-Bas", "Brouwershaven",
  "https://www.companysailing.nl/", 0, 5, 150)
o("sailingevents-muiden", "SailingEvents", "Événements d'entreprise à la voile à Muiden", "Pays-Bas", "Muiden",
  "https://www.sailingevents.nl/", 0, 0, 0)
o("challenge-ocean-lorient", "Challenge Océan (fiche Lorient La Base)", "Sortie ou régate d'entreprise sur voiliers avec équipage", "France", "Lorient",
  "https://lorientlabase.fr/product/evenements-entreprise-challenge-ocean/", 1, 10, 50)
o("open-eyes-voile-bretagne", "Open Eyes (fiche Séminaire Bretagne Entreprise)", "Défi voile et régate d'entreprise en Bretagne", "France", "Bretagne",
  "https://www.seminaire-bretagne-entreprise.fr/voile-regates-traversees/c67/pr153.html", 1, 0, 0, note="Journée ou demi-journée.")
o("skipper4you-team-building", "Skipper4you", "Défi à la voile et régate d'entreprise en Croatie", "Croatie", "Plusieurs bases",
  "https://skipper4you.com/en/team-building-sailing/", 1, 0, 0, note="D'une journée à plusieurs jours.")
o("hirschfeld-garde-match-race", "Portail Hirschfeld", "Journée de match racing en équipe sur le lac de Garde", "Italie", "Lac de Garde",
  HW + "0026636-gardasee-segel-erlebnis-pur/", 1, 0, 0)
o("hirschfeld-usedom-goelette", "Goélette Weisse Düne (portail Hirschfeld)", "Journée active en équipe sur une goélette à Usedom", "Allemagne", "Usedom",
  HW + "0027318-aktiv-segeltour-usedom/", 1, 0, 0, note="Durée de la fiche : 6 heures.")
o("hirschfeld-sail-day", "Portail Hirschfeld", "Journée voile et régate sur un lac bavarois ou souabe", "Allemagne", "Chiemsee ou lac de Constance",
  HW + "0016722-sail-day-an-bodensee-ostsee-jisselmeer/", 1, 2, 100, note="Les montants de la fiche sont des suppléments ou des estimations : non repris.")
o("hirschfeld-hambourg-incentive-3j", "Portail Hirschfeld", "Voyage d'équipe de trois jours à Hambourg avec voile", "Allemagne", "Hambourg",
  HW + "0506736-segel-incentive-in-die-hafenstadt-hamburg/", 3, 0, 0)
o("hirschfeld-ijsselmeer-2j", "Portail Hirschfeld", "Deux jours en voilier traditionnel sur l'IJsselmeer", "Pays-Bas", "IJsselmeer",
  HW + "0522003-mitsegeln-historische-staedte-ijsselmeer/", 2, 0, 0)
o("hirschfeld-garde-yacht-prive", "Portail Hirschfeld", "Journée d'équipe sur un voilier de 31 pieds au lac de Garde", "Italie", "Lac de Garde",
  HW + "0037190-privat-yachtsegeln/", 1, 2, 0, 80, "EUR", "Tarif par personne dégressif : 195 € à 2, 80 € à 5.")
o("hirschfeld-conference-sail", "Portail Hirschfeld", "Séminaire d'équipe de deux jours en voilier sur l'IJsselmeer", "Pays-Bas", "IJsselmeer",
  HW + "0523432-conference-sail-tagung-auf-dem-windjammer/", 2, 0, 40)
o("hirschfeld-garde-rive-nord", "Portail Hirschfeld", "Team building d'une journée en voilier au nord du lac de Garde", "Italie", "Lac de Garde",
  HW + "0530055-team-building-auf-einer-segelyacht-gardasee/", 1, 0, 0)
o("hirschfeld-regate-entrainement", "Portail Hirschfeld", "Entraînement de régate en équipe sur grands voiliers", "Plusieurs pays", "Plusieurs bases",
  HW + "0014087-segel-regattatraining-auf-bodensee-ostsee/", 1, 0, 0, note="Demi-journée, journée ou plusieurs jours.")
o("hirschfeld-kiel-voilier-ancien", "Portail Hirschfeld", "Journée sur un voilier ancien au départ de Kiel", "Allemagne", "Kiel",
  HW + "0002674-segeltoern-auf-der-ostsee/", 1, 0, 0, note="Durée de la fiche : 7 heures.")
o("flexisailing-team-sailing", "Flexi Sailing", "Voile en équipe avec coach à Nieuport", "Belgique", "Nieuport",
  "https://www.flexisailing.be/activities/team-sailing/", 1, 4, 150, note="« From 150 € p.p. » avec un format dès la demi-journée : montant non repris.")
o("flexisailing-regate", "Flexi Sailing", "Journée de régate en équipe à Nieuport", "Belgique", "Nieuport",
  "https://www.flexisailing.be/activities/regatta-sailing/", 1, 4, 600, note="« From 160 € p.p. » avec un format dès la demi-journée : montant non repris.")
o("more-sailing-conference", "More Sailing (article Dagens PS)", "Conférence d'entreprise en voilier", "Plusieurs pays", "Plusieurs bases",
  "https://www.dagensps.se/foretag/sa-kan-ni-segla-er-till-en-starkare-teamkansla/", 0, 0, 0, note="Article sponsorisé : Croatie, Italie, Grèce et côte ouest suédoise.")

# Lues puis écartées : une ligne à déplacer si le périmètre change.
COURT = "moins d'une journée (périmètre : 1 à 3 jours)"
for nom, lien in [
    ("Yumping Barcelone 4 h", "https://www.yumping.com/fr/bons-plans/promenades-en-bateau/barcelone/regate-de-voile-pour-team-building-barcelone-4h--o7464"),
    ("Yumping Sitges", "https://www.yumping.com/ofertas/vela/barcelona/regata-de-veleros-para-team-building-en-sitges--o65042"),
    ("Yumping Barcelone 3-5 h", "https://www.yumping.com/ofertas/vela/barcelona/regata-de-veleros-para-team-building-en-barcelona--o65041"),
    ("Yumping Barcelone 2-4 h", "https://www.yumping.com/ofertas/vela/barcelona/regata-en-veleros-para-team-building-barcelona--o43936"),
    ("Royal St George Yacht Club", "https://rsgyc.ie/sailing/corporatesailing/"),
    ("Howth Yacht Club", "https://hyc.ie/corporate"),
    ("Takamaka Annecy", "https://annecy.takamaka.fr/en/seminaire/p/Regatta-sailing-Annecy"),
    ("Zürich, Segeln mit Regattafeeling", "https://www.zuerich.com/de/touren-ausfluege/segeln-mit-regatta-feeling"),
    ("Hirschfeld Bodensee 3,5 h", HW + "0530558-teambuilding-auf-einer-segelyacht-am-bodensee/"),
    ("Hirschfeld Windjammer 4 h", HW + "0508544-teamerlebnis-auf-dem-windjammer-segelyacht/"),
    ("Hirschfeld Stadt-Land-Fluss 4 h", HW + "0513248-segel-event-stadt-land-fluss-in-hamburg/"),
    ("teamgeist Alster 1 h 30", "https://www.teamgeist.com/en/team-sailing-on-the-alster/"),
    ("SeaBookings Lisbonne 3 h", "https://seabookings.com/experience/team-building-regatta-lisbon"),
    ("Portofino Coast 3-4 h", "https://www.portofinocoast.it/?p=6990"),
    ("Visit Raahe, voilier traditionnel 4 h", "https://visitraahe.fi/en/corporate-team-sailing-guided-sail-training-experience"),
    ("Funbooker Concarneau, 2 h à la demi-journée", "https://www.funbooker.com/fr/annonce/team-building-balade-en-bateau-a-concarneau-29/voir"),
    ("teamgeist Munich 3 h", "https://www.teamgeist.com/en/sailing-munich/"),
    ("Hirschfeld Starnberg 2 h", "https://www.hirschfeld.de/event/0021440-wir-sitzen-alle-in-einem-boot/"),
    ("Club Náutico Altea 3 h", "https://www.comunitatvalenciana.com/experiencias/team-building-en-club-nautico-altea"),
]:
    hors(nom, lien, COURT)
hors("CharterCroatia", "https://chartercroatia.net/?p=39", "seul programme chiffré : 4 jours (850 € HT par personne)")
hors("Trekking Team", "https://www.trekking.ch/events/catamaran-teambuilding?lang=en", "radeau à construire, pas de la voile encadrée")
hors("Team Dynamics", "https://www.visitlisboa.com/pt-pt/locais/team-dynamics", "aucune voile sur la page lue")
hors("Freedome lac de Garde", "https://freedome.it/team-building/lago-garda/", "catalogue multi-activités, pas d'offre voile identifiée")

# Ce que le montant couvre, lu sur la même page : (unité, taxe, « à partir de »). None = taxe non précisée.
# Le comparatif ne mélange jamais un prix par personne et un prix par bateau ou par groupe.
UNITES = {
    "yumping-valence-voile-8h": ("personne", None, True),
    "saint-tropez-regate-catamaran": ("bateau", None, False),
    "funbooker-normandie-cohesion": ("personne", "HT", False),
    "andrew-simpson-corporate-day": ("groupe", None, False),
    "hirschfeld-dream-team-1j": ("personne", "TTC", False),
    "hirschfeld-incentives-maritimes": ("personne", "TTC", True),
    "hirschfeld-incentive-travemunde": ("personne", "TTC", True),
    "boat-office-wannsee": ("bateau", "HT", False),
    "b-ceed-ijsselmeer": ("personne", "HT", False),
    "funkey-north-sea": ("personne", "HT", False),
    "queenmary-keelboat-team-day": ("personne", "HT", False),
    "queenmary-keelboat-race-day": ("personne", "HT", False),
    "ucpa-toulon-decouverte": ("bateau", None, True),
    "ucpa-toulon-regate": ("bateau", None, True),
    "southampton-uni-skippered-day": ("bateau", None, False),
    "hirschfeld-garde-yacht-prive": ("personne", None, True),
    "yumping-stintino-catamaran": ("groupe", None, True),
}
for x in offres:
    if x["prix_publie"]:  # une offre à prix sans unité arrête le script
        x["prix_unite"], x["prix_taxe"], x["prix_a_partir"] = UNITES[x["cle"]]

base = {
    "releve": max(x["verifie"] for x in offres),
    "perimetre": "team building à la voile, groupe d'entreprise (6 personnes mini), 1 à 3 jours, encadré, en Europe",
    "conventions": "duree_jours = format le plus court d'au moins un jour (une page « 3 à 6 h » ou plus longue "
                   "comptant 6 h vaut 1) ; 0 dans duree_jours, groupe_min ou groupe_max = non publié sur la page lue ; "
                   "prix_publie seulement si le montant est affiché pour une formule d'au moins un jour.",
    "offres": offres,
    "hors_perimetre": ecartees,
}
cles = [x["cle"] for x in offres]
assert len(cles) == len(set(cles)), "clé en double"
SORTIE.write_text(json.dumps(base, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(offres), "offres,", len({x["pays"] for x in offres} - {"Plusieurs pays"}), "pays,",
      sum(x["prix_publie"] for x in offres), "avec prix ;", len(ecartees), "écartées ;",
      "durée non publiée :", sum(x["duree_jours"] == 0 for x in offres))
