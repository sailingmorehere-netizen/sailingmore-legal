#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Construit la page `cours.html` : un cours théorique de voile, progressif, en six langues.

Source unique du contenu : ce fichier (plan CHAPITRES + textes par langue). Rien n'est écrit à la main
dans cours.html. Les schémas ne sont pas redessinés : ils viennent de `regles.json` via
`regles_page.schema_statique()` (même dessin, mêmes légendes six langues que la page des règles).
Les liens vers le lexique (`lexique.html#<id>`) et vers les règles (`regles-de-course.html#r<numéro>`)
sont posés par le code, à partir de la notation `{id|texte}` dans les textes.

Règle de la page : une règle n'est citée que par son numéro et son intitulé exacts (RRS 2025-2028,
intitulés repris de regles.json ; COLREG 1972, intitulés du texte anglais officiel de l'OMI).

    python3 scripts/cours_page.py --ecrire    # écrit projets/sailingmore/site/cours.html

IDENTIFIANTS DE PASSAGE (propositions de texte des moniteurs, tâche 53) : chaque paragraphe du corps d'un
chapitre porte `<p id="p-<id du chapitre>-<langue>-<n>">`. <id du chapitre> = la clé de CHAPITRES (slug, pas
le numéro d'affichage, qui change si l'ordre change) ; <n> = rang 1-based du paragraphe dans la liste
`TEXTES[lang]["ch"][<id>]["p"]`. Rien n'est tiré au hasard ni de la date : la même source donne les mêmes
identifiants à chaque construction. RÈGLE D'ÉDITION : pour ne pas décaler les propositions déjà déposées,
ajouter un paragraphe À LA FIN de la liste, ne pas en insérer ni en supprimer au milieu ; remplacer le
texte d'un paragraphe garde son identifiant. Si l'on doit insérer quand même, la proposition garde
`texte_actuel` (copie au dépôt) pour retrouver le passage visé.
"""
from __future__ import annotations

import html as _html
import json
import os
import re
import sys
from pathlib import Path

RACINE = Path(os.environ.get("SITE_ROOT", str(Path(__file__).resolve().parent.parent)))
SITE = RACINE / "projets" / "sailingmore" / "site"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from site_blocks import LANGUES  # noqa: E402  (une seule liste pour toutes les pages)
URL_RRS = "https://sailing.org/inside-world-sailing/rules-regulations/racingrules/"


# ── LE CATALOGUE : une donnée, pas du HTML. L'entrée en carrés de `cours.html` est générée d'ici. ───────
# Écrire un cours = ajouter sa ligne dans COURS + son texte dans CHAPITRES / TEXTES. Rien d'autre à toucher.
# Plan de référence (statuts, ordre, notes) : projets/sailingmore/9-cours/PLAN-DES-COURS.md.
#   famille : clé de FAMILLES (l'ordre des familles est celui de FAMILLES, l'ordre des cours celui de COURS)
#   ancre   : id du chapitre dans CHAPITRES (ou "revision") → le carré pointe vers #chN-<langue>
#   t       : titre par langue ; None = le titre du chapitre lui-même (une seule source)
#   d       : une ligne par langue (fr, en, it, es, pt, de)
#   statut  : "écrit" → carré ; tout autre statut → pas de carré (jamais de tuile qui promet une page vide)
def _l(fr, en, it, es, pt, de):
    return {"fr": fr, "en": en, "it": it, "es": es, "pt": pt, "de": de}


FAMILLES = [
    {"id": "commencer", "t": _l("Commencer la voile", "Start sailing", "Iniziare a vela", "Empezar a navegar",
                                 "Começar a velejar", "Segeln lernen"),
     "s": _l("De zéro à la première sortie.", "From zero to your first outing.", "Da zero alla prima uscita.",
             "De cero a la primera salida.", "Do zero à primeira saída.", "Von null zum ersten Törn.")},
    {"id": "permis", "t": _l("Permis et diplôme", "Licences and certificates", "Patenti e diplomi",
                             "Titulaciones y diplomas", "Cartas e diplomas", "Scheine und Zeugnisse"),
     "s": _l("Ce qui est interrogé à l'examen.", "What the exam asks.", "Ciò che si chiede all'esame.",
             "Lo que se pregunta en el examen.", "O que é perguntado no exame.", "Was in der Prüfung gefragt wird.")},
    {"id": "perfectionnement", "t": _l("Perfectionnement", "Improve", "Perfezionamento", "Perfeccionamiento",
                                       "Aperfeiçoamento", "Für Fortgeschrittene"),
     "s": _l("Une fois qu'on sait déjà naviguer.", "Once you can already sail.", "Quando già si sa navigare.",
             "Cuando ya sabes navegar.", "Quando já se sabe navegar.", "Wenn man schon segeln kann.")},
    {"id": "regate", "t": _l("Régate", "Racing", "Regata", "Regata", "Regata", "Regatta"),
     "s": _l("Se mesurer, en respectant les règles.", "Measure yourself, by the rules.", "Misurarsi, rispettando le regole.",
             "Medirse, respetando las reglas.", "Medir forças, respeitando as regras.", "Sich messen, nach den Regeln.")},
    {"id": "meteo", "t": _l("Météo", "Weather", "Meteo", "Meteorología", "Meteorologia", "Wetter"),
     "s": _l("Le même ciel, quatre plans d'eau.", "The same sky, four stretches of water.", "Lo stesso cielo, quattro specchi d'acqua.",
             "El mismo cielo, cuatro aguas distintas.", "O mesmo céu, quatro planos de água.", "Derselbe Himmel, vier Reviere.")},
]

# Textes de l'entrée (titre de section, lien du carré, sommaire replié).
ENTREE = {
    "h2": _l("Choisir un cours", "Choose a course", "Scegli un corso", "Elige un curso", "Escolha um curso", "Kurs wählen"),
    "lire": _l("Lire le cours", "Read the course", "Leggi il corso", "Leer el curso", "Ler o curso", "Kurs lesen"),
    "sommaire": _l("Sommaire", "Contents", "Indice", "Índice", "Índice", "Inhalt"),
}

# Pictogrammes au trait, 24 × 24, même style que l'accueil.
ICONES = {
    "bateau": '<path d="M3 15h18l-3 5H6zM12 3v12M12 4l6 9h-6"/>',
    "vent": '<path d="M3 8h11a3 3 0 1 0-3-3M3 12h15a3 3 0 1 1-3 3M3 16h7"/>',
    "voiles": '<path d="M12 3v14M12 4c4 2 6 6 6 11h-6M12 7c-3 2-5 5-5 8h5M4 19h16l-2 2H6z"/>',
    "cap": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
    "marees": '<path d="M3 9c3 0 3-2 6-2s3 2 6 2 3-2 6-2M3 15c3 0 3-2 6-2s3 2 6 2 3-2 6-2"/>',
    "meteo": '<path d="M7 18a4 4 0 0 1-.5-8A6 6 0 0 1 18 11a3.5 3.5 0 0 1-.5 7z"/>',
    "balisage": '<path d="M12 3v5M9 8h6l2 9H7zM5 21h14"/>',
    "abordage": '<path d="M4 18 10 6l2 12zM20 18 14 6l-2 12z"/>',
    "depart": '<path d="M6 21V4M6 4h11l-2 4 2 4H6"/>',
    "priorites": '<path d="M4 8h12M12 4l4 4-4 4M20 16H8M12 12l-4 4 4 4"/>',
    "marques": '<circle cx="12" cy="15" r="5"/><path d="M12 10V3l5 2-5 2"/>',
    "securite": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="m5.6 5.6 3.6 3.6M14.8 14.8l3.6 3.6M18.4 5.6l-3.6 3.6M9.2 14.8l-3.6 3.6"/>',
    "pavillons": '<path d="M5 21V3M5 4h14v7H5M12 4v7"/>',
    "vhf": '<rect x="8" y="3" width="8" height="18" rx="2"/><path d="M11 17h2M10 7h4"/>',
    "examen": '<path d="M5 4h14v16H5zM8 9l2 2 3-4M8 16h8"/>',
}

COURS = [
    # 1. Commencer la voile
    {"famille": "commencer", "id": "vocabulaire", "ancre": "vocabulaire", "icone": "bateau", "statut": "écrit", "t": None,
     "d": _l("Les parties du bateau et les mots pour les nommer.", "The parts of the boat and the words to name them.",
             "Le parti della barca e le parole per nominarle.", "Las partes del barco y las palabras para nombrarlas.",
             "As partes do barco e as palavras para as nomear.", "Die Teile des Bootes und ihre Namen.")},
    {"famille": "commencer", "id": "vent", "ancre": "vent", "icone": "vent", "statut": "écrit", "t": None,
     "d": _l("D'où vient le vent, et les allures par rapport à lui.", "Where the wind comes from, and the points of sail.",
             "Da dove viene il vento e le andature rispetto a esso.", "De dónde viene el viento y los rumbos respecto a él.",
             "De onde vem o vento e os andamentos em relação a ele.", "Woher der Wind weht und die Kurse zum Wind.")},
    {"famille": "commencer", "id": "equiper", "ancre": "equiper", "icone": "securite", "statut": "écrit", "t": None,
     "d": _l("Gilet, harnais, vêtements : ce qui sauve avant ce qui sert.", "Lifejacket, harness, clothing: what saves before what serves.",
             "Giubbotto, imbracatura, abiti: ciò che salva prima di ciò che serve.", "Chaleco, arnés, ropa: lo que salva antes de lo que sirve.",
             "Colete, arnês, roupa: o que salva antes do que serve.", "Weste, Gurt, Kleidung: erst was rettet, dann was nützt.")},
    {"famille": "commencer", "id": "embarquer", "ancre": "embarquer", "icone": "bateau", "statut": "écrit", "t": None,
     "d": _l("Les trois premières minutes : monter à bord, larguer, sortir du port.", "The first three minutes: stepping aboard, casting off, leaving harbour.",
             "I primi tre minuti: salire a bordo, mollare, uscire dal porto.", "Los tres primeros minutos: embarcar, largar, salir del puerto.",
             "Os três primeiros minutos: embarcar, largar, sair do porto.", "Die ersten drei Minuten: einsteigen, ablegen, den Hafen verlassen.")},
    {"famille": "commencer", "id": "pavillons", "ancre": "pavillons", "icone": "pavillons", "statut": "écrit", "t": None,
     "d": _l("Les 42 pavillons de la navigation : lettres, chiffres, substituts.", "The 42 navigation flags: letters, numerals, substitutes.",
             "Le 42 bandiere dell'alfabeto nautico, una per una.", "Las 42 banderas del alfabeto marino, una a una.",
             "As 42 bandeiras do alfabeto marítimo, uma a uma.", "Die 42 Flaggen des Flaggenalphabets, eine nach der anderen.")},
    # 2. Permis et diplôme
    {"famille": "permis", "id": "cap", "ancre": "cap", "icone": "cap", "statut": "écrit", "t": None,
     "d": _l("Lire la carte, tenir un cap, estimer sa position.", "Read the chart, hold a course, estimate your position.",
             "Leggere la carta, tenere la rotta, stimare la posizione.", "Leer la carta, mantener un rumbo, estimar la posición.",
             "Ler a carta, manter um rumo, estimar a posição.", "Karte lesen, Kurs halten, Position schätzen.")},
    {"famille": "permis", "id": "marees", "ancre": "marees", "icone": "marees", "statut": "écrit", "t": None,
     "d": _l("Pleine mer, basse mer, amplitude et courants.", "High and low water, tidal range and streams.",
             "Alta e bassa marea, escursione e correnti.", "Pleamar, bajamar, amplitud y corrientes.",
             "Preia-mar, baixa-mar, amplitude e correntes.", "Hoch- und Niedrigwasser, Tidenhub und Strom.")},
    {"famille": "permis", "id": "meteo", "ancre": "meteo", "icone": "meteo", "statut": "écrit", "t": None,
     "d": _l("Lire un bulletin, comprendre le vent et le ciel.", "Read a forecast, understand wind and sky.",
             "Leggere un bollettino, capire vento e cielo.", "Leer un parte, entender el viento y el cielo.",
             "Ler um boletim, perceber o vento e o céu.", "Wetterbericht lesen, Wind und Himmel verstehen.")},
    {"famille": "permis", "id": "balisage", "ancre": "balisage", "icone": "balisage", "statut": "écrit", "t": None,
     "d": _l("Les bouées et les feux, région A (AISM/IALA).", "Buoys and lights, region A (IALA).",
             "Boe e fari, regione A (IALA).", "Boyas y luces, región A (AISM/IALA).",
             "Bóias e luzes, região A (AISM/IALA).", "Tonnen und Feuer, Region A (IALA).")},
    {"famille": "permis", "id": "abordage", "ancre": "abordage", "icone": "abordage", "statut": "écrit", "t": None,
     "d": _l("Qui s'écarte de qui en mer : COLREG / RIPAM.", "Who gives way to whom at sea: COLREG.",
             "Chi dà la precedenza in mare: COLREG.", "Quién cede el paso en el mar: COLREG.",
             "Quem cede passagem no mar: COLREG.", "Wer wem auf See ausweicht: KVR/COLREG.")},
    {"famille": "permis", "id": "revision", "ancre": "revision", "icone": "examen", "statut": "écrit", "t": None,
     "d": _l("Quatre questions qui reprennent tout le cours.", "Four questions covering the whole course.",
             "Quattro domande che riprendono tutto il corso.", "Cuatro preguntas que retoman todo el curso.",
             "Quatro perguntas que retomam todo o curso.", "Vier Fragen zum ganzen Kurs.")},
    {"famille": "permis", "id": "vhf", "ancre": "vhf", "icone": "vhf", "statut": "écrit", "t": None,
     "d": _l("Canal 16, MAYDAY, procédure et canaux.", "Channel 16, MAYDAY, procedure and channels.",
             "Canale 16, MAYDAY, procedura e canali.", "Canal 16, MAYDAY, procedimiento y canales.",
             "Canal 16, MAYDAY, procedimento e canais.", "Kanal 16, MAYDAY, Verfahren und Kanäle.")},
    # 3. Perfectionnement
    {"famille": "perfectionnement", "id": "manoeuvres", "ancre": "manoeuvres", "icone": "voiles", "statut": "écrit", "t": None,
     "d": _l("Régler les voiles selon l'allure et manœuvrer.", "Trim the sails for the point of sail and manoeuvre.",
             "Regolare le vele secondo l'andatura e manovrare.", "Regular las velas según el rumbo y maniobrar.",
             "Regular as velas conforme o andamento e manobrar.", "Segel nach dem Kurs trimmen und manövrieren.")},
    {"famille": "perfectionnement", "id": "securite", "ancre": "securite", "icone": "securite", "statut": "écrit", "t": None,
     "d": _l("Ce qui protège l'équipage, et ce que la règle 1 impose.", "What protects the crew, and what rule 1 requires.",
             "Ciò che protegge l'equipaggio e ciò che impone la regola 1.", "Lo que protege a la tripulación y lo que exige la regla 1.",
             "O que protege a tripulação e o que a regra 1 exige.", "Was die Crew schützt und was Regel 1 verlangt.")},
    # 4. Régate
    {"famille": "regate", "id": "depart", "ancre": "depart", "icone": "depart", "statut": "écrit", "t": None,
     "d": _l("La procédure de départ, les rappels, les pénalités.", "The starting sequence, recalls and penalties.",
             "La procedura di partenza, i richiami, le penalità.", "El procedimiento de salida, las llamadas, las penalizaciones.",
             "O procedimento de partida, as chamadas, as penalizações.", "Startablauf, Rückrufe, Strafen.")},
    {"famille": "regate", "id": "priorites", "ancre": "priorites", "icone": "priorites", "statut": "écrit", "t": None,
     "d": _l("Qui a la priorité entre deux bateaux, avec 50 situations.", "Who has right of way between two boats, with 50 situations.",
             "Chi ha la precedenza tra due barche, con 50 situazioni.", "Quién tiene prioridad entre dos barcos, con 50 situaciones.",
             "Quem tem prioridade entre dois barcos, com 50 situações.", "Wer zwischen zwei Booten Wegerecht hat, mit 50 Situationen.")},
    {"famille": "regate", "id": "marques", "ancre": "marques", "icone": "marques", "statut": "écrit", "t": None,
     "d": _l("Place à la marque, obstacles et pénalités.", "Mark-room, obstructions and penalties.",
             "Spazio alla boa, ostacoli e penalità.", "Espacio en la baliza, obstáculos y penalizaciones.",
             "Espaço na marca, obstáculos e penalizações.", "Raum an der Tonne, Hindernisse und Strafen.")},
    {"famille": "regate", "id": "signaux_course", "ancre": "signaux_course", "icone": "pavillons", "statut": "écrit", "t": None,
     "d": _l("Les 16 signaux de course, chacun avec sa règle.", "The 16 race signals, each with its rule.",
             "I 16 segnali di regata, ciascuno con la sua regola.", "Las 16 señales de regata, cada una con su regla.",
             "Os 16 sinais de regata, cada um com a sua regra.", "Die 16 Wettfahrtsignale, jedes mit seiner Regel.")},
    # 5. Météo : le même ciel, quatre plans d'eau
    {"famille": "meteo", "id": "meteo-lac", "ancre": "meteo-lac", "icone": "meteo", "statut": "écrit", "t": None,
     "d": _l("Pas de marée, une brise qui a ses heures, des rives qui tordent le vent, l'orage du soir.", "No tide, a breeze with its own hours, shores that bend the wind, the evening storm.", "Niente marea, una brezza con i suoi orari, rive che torcono il vento, il temporale della sera.", "Sin marea, una brisa con su horario, orillas que retuercen el viento, la tormenta de la tarde.", "Sem maré, uma brisa com horário, margens que torcem o vento, a trovoada do fim da tarde.", "Keine Tide, eine Brise mit Fahrplan, Ufer, die den Wind verbiegen, das Abendgewitter.")},
    {"famille": "meteo", "id": "meteo-cotier", "ancre": "meteo-cotier", "icone": "meteo", "statut": "écrit", "t": None,
     "d": _l("Bulletin côtier, marée contre vent, brises, brouillard, vagues.", "Coastal forecast, tide against wind, breezes, fog, waves.",
             "Bollettino costiero, marea contro vento, brezze, nebbia, onde.", "Parte costero, marea contra viento, brisas, niebla, olas.",
             "Boletim costeiro, maré contra vento, brisas, nevoeiro, ondas.", "Küstenbericht, Strom gegen Wind, Brisen, Nebel, Wellen.")},
    {"famille": "meteo", "id": "meteo-offshore", "ancre": "meteo-offshore", "icone": "meteo", "statut": "écrit", "t": None,
     "d": _l("Fichiers GRIB, modèles du globe, ensembles, systèmes, recevoir sa météo sans réseau.", "GRIB files, global models, ensembles, weather systems, getting forecasts without a network.",
             "File GRIB, modelli globali, ensemble, sistemi, ricevere il meteo senza rete.", "Archivos GRIB, modelos globales, conjuntos, sistemas, recibir el tiempo sin red.",
             "Ficheiros GRIB, modelos globais, ensembles, sistemas, receber o tempo sem rede.", "GRIB-Dateien, Globalmodelle, Ensembles, Wettersysteme, Wetter ohne Netz empfangen.")},
    {"famille": "meteo", "id": "meteo-regate", "ancre": "meteo-regate", "icone": "meteo", "statut": "écrit", "t": None,
     "d": _l("Lire le plan d'eau, les bascules, le relief, le ciel, la décision du jour J.", "Reading the course, wind shifts, terrain, the sky, the race-day decision.",
             "Leggere il campo, le rotazioni, il rilievo, il cielo, la decisione del giorno.", "Leer el campo, las rotaciones, el relieve, el cielo, la decisión del día.",
             "Ler o campo, as rotações, o relevo, o céu, a decisão do dia.", "Revier lesen, Winddrehungen, Relief, Himmel, die Entscheidung am Regattatag.")},
]

# ── Le plan : l'ordre est la progression. Chaque chapitre ne suppose que les précédents. ──────────────
# regles : clés "rrs:<numéro>" ou "col:<numéro>", rendues avec leur numéro et leur intitulé exacts.
# schemas : clés (cle) de regles.json dont on injecte le schéma, via regles_page.schema_statique().
CHAPITRES = [
    {"id": "vocabulaire", "schemas": [], "regles": []},
    {"id": "vent", "schemas": [], "regles": []},
    {"id": "manoeuvres", "schemas": [], "regles": []},
    {"id": "cap", "schemas": [], "regles": []},
    {"id": "marees", "schemas": [], "regles": []},
    {"id": "meteo", "schemas": [], "regles": []},
    {"id": "balisage", "schemas": [], "regles": ["col:25"]},
    {"id": "abordage", "schemas": [], "regles": ["col:5", "col:7", "col:8", "col:12", "col:13", "col:14",
                                                  "col:15", "col:16", "col:17", "col:18"]},
    {"id": "depart", "schemas": [], "regles": ["rrs:26", "rrs:29", "rrs:30", "rrs:28", "rrs:31"]},
    # Le chapitre porte le simulateur : 50 situations qui font appliquer ce qui vient d'être lu
    # (Nicolas, 24/11/2026 : « pour simulateur tu ranges ça dans la section cours »). Le simulateur
    # reste une page à part entière (`simulateur.html`) ; celui du cours vient du même fichier.
    {"id": "priorites", "a_simulateur": True, "schemas": ["10", "11", "12"],
     "regles": ["rrs:10", "rrs:11", "rrs:12", "rrs:13", "rrs:14", "rrs:15", "rrs:16", "rrs:17"]},
    {"id": "marques", "schemas": ["18", "44"], "regles": ["rrs:18", "rrs:19", "rrs:20", "rrs:44", "rrs:2"]},
    {"id": "securite", "schemas": [], "regles": ["rrs:1"]},
    # Les pavillons (24/11/2026) : l'alphabet marin et le Code international de signaux, une page par
    # pavillon, la grille de navigation. Les blocs sont dessinés par `pavillons_cours.py`, à partir de
    # `pavillons.json` (42 pavillons) — les règles citées y portent leur propre lien.
    {"id": "pavillons", "pavillons": True, "schemas": [], "regles": []},
    # Les pavillons de course : chaque signal renvoie à la règle qui le décrit (RRS 26 à 61).
    {"id": "signaux_course", "signaux": True, "schemas": [], "regles": []},
    # La VHF : usage, procédure et canaux.
    {"id": "vhf", "vhf": True, "schemas": [], "regles": []},
    # La météo par plan d'eau (29/11/2026) : le chapitre « meteo » reste le socle commun.
    {"id": "meteo-cotier", "schemas": [], "regles": []},
    {"id": "meteo-regate", "schemas": [], "regles": []},
    {"id": "meteo-lac", "schemas": [], "regles": []},
    {"id": "meteo-offshore", "schemas": [], "regles": []},
]

# Intitulés RRS 2025-2028 : repris de regles.json (ordre : fr, en, it, es, pt, de).
RRS_T = {
    "1": ("Sécurité", "Safety", "Sicurezza", "Seguridad", "Segurança", "Sicherheit"),
    "2": ("Esprit sportif et fair-play", "Fair Sailing", "Correttezza sportiva", "Navegación leal", "Navegação leal", "Faires Segeln"),
    "10": ("Sur des amures opposées", "On Opposite Tacks", "Su mure opposte", "En bordos opuestos", "Em amuras opostas", "Auf entgegengesetztem Bug"),
    "11": ("Sur la même amure, engagés", "On the Same Tack, Overlapped", "Sulla stessa mura, in overlap", "En el mismo bordo, con overlap", "Na mesma amura, com sobreposição", "Auf demselben Bug, überlappend"),
    "12": ("Sur la même amure, non engagés", "On the Same Tack, Not Overlapped", "Sulla stessa mura, non in overlap", "En el mismo bordo, sin overlap", "Na mesma amura, sem sobreposição", "Auf demselben Bug, nicht überlappend"),
    "13": ("En virant de bord", "While Tacking", "Durante la virata", "Mientras vira por avante", "Durante a viragem", "Beim Wenden"),
    "14": ("Éviter le contact", "Avoiding Contact", "Evitare il contatto", "Evitar el contacto", "Evitar o contacto", "Kontakt vermeiden"),
    "15": ("Acquérir la priorité", "Acquiring Right of Way", "Acquisire il diritto di rotta", "Adquirir el derecho de paso", "Adquirir o direito de passagem", "Wegerecht erwerben"),
    "16": ("Changer de route", "Changing Course", "Cambiare rotta", "Cambiar de rumbo", "Mudar de rumo", "Kursänderung"),
    "17": ("Sur la même amure ; route normale", "On the Same Tack; Proper Course", "Sulla stessa mura; rotta propria", "En el mismo bordo; rumbo propio", "Na mesma amura; rumo próprio", "Auf demselben Bug; Raumkurs"),
    "18": ("Place à la marque", "Mark-Room", "Spazio alla boa", "Espacio en la baliza", "Espaço na marca", "Raum an der Tonne"),
    "19": ("Place pour passer un obstacle", "Room to Pass an Obstruction", "Spazio per passare un ostacolo", "Espacio para pasar un obstáculo", "Espaço para passar um obstáculo", "Raum zum Passieren eines Hindernisses"),
    "20": ("Place pour virer à un obstacle", "Room to Tack at an Obstruction", "Spazio per virare a un ostacolo", "Espacio para virar en un obstáculo", "Espaço para virar num obstáculo", "Raum zum Wenden an einem Hindernis"),
    "26": ("Départ des courses", "Starting Races", "Partenza delle regate", "Salida de las regatas", "Partida das regatas", "Starten von Wettfahrten"),
    "28": ("Suivre le parcours", "Sailing the Course", "Seguire il percorso", "Navegar el recorrido", "Navegar o percurso", "Den Kurs segeln"),
    "29": ("Rappels", "Recalls", "Richiami", "Llamadas", "Chamadas", "Rückrufe"),
    "30": ("Pénalités au départ", "Starting Penalties", "Penalità di partenza", "Penalizaciones de salida", "Penalizações de partida", "Startstrafen"),
    "31": ("Toucher une marque", "Touching a Mark", "Toccare una boa", "Tocar una baliza", "Tocar numa marca", "Eine Tonne berühren"),
    "44": ("Pénalités au moment de l'incident", "Penalties at the Time of an Incident", "Penalità al momento dell'incidente", "Penalizaciones en el momento del incidente", "Penalizações no momento do incidente", "Strafen zum Zeitpunkt des Vorfalls"),
}
# Libellé affiché pour RRS : "RRS <n>" ; sous-alinéa quand la phrase ne porte que sur lui.
RRS_LIB = {"1": "1.1", "18": "18.2", "44": "44.1"}

# COLREG 1972 : intitulés du texte anglais officiel (OMI), identiques dans toutes les langues.
COL_T = {
    "5": "Look-out", "7": "Risk of Collision", "8": "Action to Avoid Collision", "12": "Sailing Vessels",
    "13": "Overtaking", "14": "Head-on Situation", "15": "Crossing Situation",
    "16": "Action by Give-way Vessel", "17": "Action by Stand-on Vessel",
    "18": "Responsibilities Between Vessels", "25": "Sailing Vessels Underway and Vessels Under Oars",
}
COL_LIB = {"12": "12 a)", "13": "13 a)", "14": "14 a)", "15": "15 a)", "17": "17 a)", "18": "18 a)", "25": "25 a)"}

# ── Les textes. Notation {id|texte} = lien vers lexique.html#id. ───────────────────────────────────────
TEXTES = {}

TEXTES["fr"] = {
    "titre": "Cours théoriques de voile",
    "desc": "Un cours de voile théorique, gratuit, en {n} chapitres : vocabulaire, allures, cap, marées, météo, balisage, RIPAM/COLREG et règles de course (RRS 2025-2028), avec exercices corrigés.",
    "h1": "Cours théoriques de voile",
    "intro": "Un cours complet et gratuit, du vocabulaire du bateau jusqu'aux notions de base du permis côtier, en {n} chapitres. Chaque chapitre ne suppose que les précédents : lisez-les dans l'ordre. Chaque règle est citée par son numéro et son intitulé exacts, avec ce qu'elle oblige ; chaque chapitre se termine par un exercice corrigé, et le cours par quatre questions de révision. Aucune inscription n'est demandée.",
    "sommaire": "Sommaire — {n} chapitres", "chap": "Chapitre", "regles": "Règles citées", "exo": "Exercice", "corr": "Correction",
    "haut": "↑ Sommaire", "rev": "Révision du cours", "rev_intro": "Quatre questions qui reprennent l'ensemble du cours.", "schema": "Schémas",
    "note": "Sources : Racing Rules of Sailing 2025-2028 (World Sailing, {lien}) ; COLREG 1972 (OMI), appliqué en France sous le nom de RIPAM, dont les intitulés sont ceux du texte anglais officiel ; balisage AISM/IALA, région A. Ces résumés ne remplacent pas les textes, qui font foi ; les cas particuliers ne sont pas traités, et le cours ne remplace ni une formation pratique ni l'examen.",
    "regles_texte": {
        "rrs:10": "Quand deux bateaux sont sur des amures opposées, le bateau bâbord amures s'écarte du bateau tribord amures.",
        "rrs:11": "Quand deux bateaux sont sur la même amure et engagés, le bateau au vent s'écarte du bateau sous le vent.",
        "rrs:12": "Quand deux bateaux sont sur la même amure et non engagés, le bateau qui est derrière s'écarte du bateau qui est devant.",
        "rrs:13": "Après être passé face au vent, un bateau s'écarte des autres jusqu'à ce qu'il soit au plus près ; pendant ce temps, les règles 10, 11 et 12 ne s'appliquent pas à lui.",
        "rrs:14": "Un bateau évite le contact avec un autre si c'est raisonnablement possible ; même prioritaire, il doit agir dès qu'il est clair que l'autre ne s'écarte pas.",
        "rrs:15": "Quand un bateau acquiert la priorité, il laisse d'abord à l'autre la place de s'écarter, sauf si c'est l'action de l'autre qui la lui donne.",
        "rrs:16": "Quand un bateau prioritaire change de route, il laisse à l'autre la place de s'écarter.",
        "rrs:17": "Si un bateau qui était derrière devient engagé à moins de deux longueurs de coque sous le vent d'un bateau sur la même amure, il ne doit pas naviguer plus haut que sa route normale, sauf s'il passe promptement derrière l'autre.",
        "rrs:18": "Quand des bateaux doivent laisser une marque du même côté et que l'un d'eux est dans la zone (trois longueurs de coque), le bateau extérieur, s'ils sont engagés, donne la place à la marque au bateau intérieur.",
        "rrs:19": "Quand des bateaux engagés passent un obstacle, le bateau extérieur donne au bateau intérieur la place de passer entre lui et l'obstacle.",
        "rrs:20": "Un bateau qui approche d'un obstacle peut héler pour avoir la place de virer ; le bateau hélé répond en virant aussitôt ou en disant « Vire », puis il laisse cette place.",
        "rrs:44": "Un bateau qui a peut-être enfreint une règle de la partie 2 ou la règle 31 peut s'exonérer en effectuant promptement une pénalité de deux tours (chaque tour comprend un virement et un empannage) après s'être écarté des autres ; un seul tour suffit pour la règle 31 ; en cas de dommage grave ou d'avantage significatif, la pénalité est l'abandon.",
        "rrs:2": "Les bateaux et leurs propriétaires s'affrontent selon les principes reconnus de sportivité et de franc-jeu ; un bateau n'est pénalisé sur ce fondement que s'il est clairement établi qu'il les a enfreints.",
        "rrs:1": "Un bateau ou un concurrent apporte toute l'aide possible à toute personne ou tout navire en danger.",
        "rrs:26": "Le départ suit une séquence de signaux : avertissement cinq minutes avant le signal de départ (sauf autre délai fixé par l'avis de course ou les instructions de course), préparatoire quatre minutes avant, retrait du pavillon préparatoire une minute avant, départ à zéro ; ce sont les signaux visuels qui font foi, pas le son.",
        "rrs:29": "Si, à son signal de départ, une partie de la coque d'un bateau est du côté parcours de la ligne, ou si un bateau doit respecter la règle 30.1, le comité envoie le pavillon X avec un signal sonore (rappel individuel), sauf quand la règle 30.3 ou 30.4 s'applique. S'il ne peut pas identifier les bateaux en faute ou s'il y a eu une erreur dans la procédure, il peut signaler un rappel général (Premier Substitut avec deux signaux sonores).",
        "rrs:30": "Quand le pavillon I a été envoyé, un bateau dont une partie de la coque est du côté parcours de la ligne de départ ou d'un de ses prolongements pendant la dernière minute avant son signal de départ doit, avant de prendre le départ, passer par un prolongement de la ligne jusqu'à avoir toute sa coque du côté pré-départ (règle 30.1).",
        "rrs:28": "Un bateau part, suit le parcours décrit dans les instructions de course, puis finit.",
        "rrs:31": "Pendant la course, un bateau ne touche pas une marque de départ avant son départ, une marque qui commence, délimite ou termine le bord sur lequel il navigue, ni une marque d'arrivée après avoir fini.",
        "col:5": "Tout navire maintient en permanence une veille appropriée, visuelle et auditive, par tous les moyens disponibles.",
        "col:7": "Un navire utilise tous les moyens disponibles pour déterminer s'il y a risque d'abordage ; en cas de doute, ce risque est réputé exister, notamment si le relèvement d'un navire qui approche ne change pas de façon appréciable.",
        "col:8": "Une manœuvre pour éviter l'abordage est franche, faite largement à temps et assez ample pour être vue de l'autre navire ; on évite une succession de petits changements.",
        "col:12": "Deux voiliers : s'ils reçoivent le vent de bords différents, celui qui le reçoit par bâbord s'écarte de la route de l'autre ; s'ils le reçoivent du même bord, le voilier au vent s'écarte de la route du voilier sous le vent.",
        "col:13": "Tout navire qui en rattrape un autre s'écarte de sa route ; est rattrapant celui qui arrive de plus de 22,5° sur l'arrière du travers de l'autre.",
        "col:14": "Deux navires à propulsion mécanique qui se présentent debout à debout modifient chacun leur route sur tribord et se croisent bâbord contre bâbord.",
        "col:15": "Deux navires à propulsion mécanique dont les routes se croisent : celui qui voit l'autre sur tribord s'écarte et évite, si possible, de passer devant lui.",
        "col:16": "Le navire qui doit s'écarter de la route d'un autre agit le plus tôt possible et franchement pour passer bien à l'écart.",
        "col:17": "Le navire qui n'a pas à s'écarter conserve cap et vitesse ; il peut manœuvrer dès qu'il est évident que l'autre ne s'écarte pas, et il doit le faire si l'abordage ne peut plus être évité par la seule manœuvre de l'autre.",
        "col:18": "Un navire à propulsion mécanique faisant route s'écarte de la route d'un navire à voile (ainsi que d'un navire qui ne gouverne pas, à capacité de manœuvre restreinte ou qui pêche).",
        "col:25": "Un navire à voile faisant route montre des feux de côté (rouge à bâbord, vert à tribord) et un feu de poupe blanc.",
    },
    "ch": {
        "vocabulaire": {
            "t": "Le bateau et son vocabulaire",
            "p": ["Un voilier se décrit par ses parties. La {coque|coque} est le corps du bateau ; l'{etrave|étrave} en est l'avant, l'{etambot|étambot} l'arrière. Le {pont|pont} la recouvre, et le {cockpit|cockpit} est l'espace où l'on s'installe pour barrer.",
                  "Quand on regarde vers l'avant, {babord|bâbord} est à gauche (feu rouge, la nuit) et {tribord|tribord} à droite (feu vert).",
                  "Le {mat|mât} porte les voiles : la {grand-voile|grand-voile}, fixée au mât et à la {bome|bôme}, et, à l'avant, le {foc|foc} ou le {genois|génois}. On les monte avec les {drisse|drisses} et on les règle avec les {ecoute|écoutes}. À bord, une corde s'appelle un {bout|bout}.",
                  "Sous l'eau, la {quille|quille} limite la dérive et son {lest|lest} redresse le bateau ; le {safran|safran}, commandé par la {barre|barre}, le dirige."],
            "q": "Vous êtes à la barre et regardez vers l'étrave. De quel côté est tribord, et quelle couleur de feu y est placée la nuit ?",
            "a": "À droite ; le feu de tribord est vert (bâbord, à gauche, porte le feu rouge).",
        },
        "vent": {
            "t": "Le vent et les allures",
            "p": ["Le vent se nomme d'après le point d'où il vient : un vent du nord souffle vers le sud. Le côté d'où il vient se dit {au-vent|au vent} ; le côté opposé, {sous-le-vent|sous le vent}.",
                  "Un voilier ne peut pas avancer face au vent : de part et d'autre de cette direction, sur environ 45 degrés, s'étend la {zone-de-non-vent|zone de non-vent}. Il avance dans toutes les autres directions, appelées {allure|allures}.",
                  "De la plus proche du vent à la plus éloignée : le {pres|près} (environ 45° du vent), le {bon-plein|bon plein}, le {travers|travers} (90°), le {largue|largue} (environ 120° à 135°) et le {vent-arriere|vent arrière} (180°).",
                  "L'amure dit de quel côté le vent arrive : {tribord-amures|tribord amures} s'il arrive par la droite du bateau, {babord-amures|bâbord amures} par la gauche.",
                  "À bord, on sent le {vent-apparent|vent apparent}, somme du {vent-reel|vent réel} et du vent créé par l'avancée du bateau ; il semble venir plus de l'avant que le vent réel."],
            "q": "Le vent arrive de la droite, perpendiculairement à l'axe du bateau. Quelle allure, quelle amure ?",
            "a": "Le travers, tribord amures (le vent arrive par tribord).",
        },
        "manoeuvres": {
            "t": "Régler les voiles et manœuvrer",
            "p": ["On règle les voiles selon l'allure : on {border|borde} (on tire l'écoute) pour aller vers le vent, on {choquer|choque} (on relâche) pour s'en éloigner. Une voile qui {faseyer|fasaye}, c'est-à-dire qui bat, est trop choquée.",
                  "Pour changer de direction : {lofer|lofer}, c'est se rapprocher du vent ; {abattre|abattre}, c'est s'en éloigner.",
                  "{virer|Virer} de bord, c'est faire passer l'avant du bateau face au vent ; on prévient l'équipage par « {pare-a-virer|pare à virer} ». {empanner|Empanner}, c'est faire passer l'arrière dans l'axe du vent : la bôme traverse le bateau d'un bord à l'autre, ce qui est dangereux ; on annonce « {pare-a-empanner|pare à empanner} » et on respecte la consigne {attention-a-la-bome|attention à la bôme}.",
                  "Quand le vent forcit, le bateau {gite|gîte} davantage : on choque les écoutes, on lofe doucement, ou l'on {prendre-un-ris|prend un ris}, c'est-à-dire que l'on réduit la surface de la grand-voile."],
            "q": "Le vent forcit et le bateau gîte trop. Citez deux gestes pour le soulager.",
            "a": "Choquer les écoutes (surtout la grand-voile) et prendre un ris ; on peut aussi lofer un peu pour que les voiles portent moins.",
        },
        "cap": {
            "t": "Cap, distance et carte",
            "p": ["Le {cap|cap} est la direction du bateau, en degrés de 0 à 360 à partir du nord : 090° est plein est, 180° plein sud, 270° plein ouest.",
                  "Le {noeud-vitesse|nœud} est l'unité de vitesse : un mille nautique par heure. Un mille vaut 1 852 mètres, soit une minute de latitude, que l'on lit sur l'échelle verticale de la carte. Distance = vitesse × temps.",
                  "Le compas donne le cap compas. Corrigé de la déviation (propre au bateau), il donne le cap magnétique ; corrigé de la déclinaison (écart entre nord magnétique et nord vrai, indiquée sur la carte), il donne le cap vrai, la direction de l'axe du bateau par rapport au nord vrai. Pour rejoindre un point, on trace sur la carte la route à suivre sur le fond ; on en déduit le cap vrai à tenir en tenant compte du courant et de la dérive due au vent. Une déclinaison ouest se compte en négatif : cap vrai = cap magnétique + déclinaison.",
                  "Le vent pousse le bateau de côté et l'écarte de la direction où il pointe : c'est la {derive|dérive} ; la route suivie par rapport à l'eau s'appelle la route surface. Le courant, lui, déplace la masse d'eau, et le bateau avec elle. En combinant la route surface et le courant, chacun avec sa direction et sa vitesse, on obtient la {route-fond|route fond}, la route réellement suivie sur le fond, qui peut différer du cap."],
            "q": "Vous naviguez à 6 nœuds. En combien de temps parcourez-vous 15 milles ?",
            "a": "15 ÷ 6 = 2,5 heures, soit 2 h 30.",
        },
        "marees": {
            "t": "Marées et courants",
            "p": ["La {maree|marée} est la montée et la descente de la mer, deux fois par jour environ. La mer monte pendant le {flot|flot} jusqu'à la {pleine-mer|pleine mer}, puis descend pendant le {jusant|jusant} jusqu'à la {basse-mer|basse mer}. Il s'écoule environ six heures entre une pleine mer et une basse mer.",
                  "Le {marnage|marnage} est la différence de hauteur entre pleine mer et basse mer. À l'{etale|étale}, au moment de la renverse, il n'y a presque pas de {courant|courant} de marée.",
                  "La règle des douzièmes estime la hauteur en cours de marée : sur le marnage, l'eau monte de 1/12 la première heure, 2/12 la deuxième, 3/12 la troisième, 3/12 la quatrième, 2/12 la cinquième, 1/12 la sixième.",
                  "Le courant de marée porte le bateau : favorable, il aide ; contraire, il freine. Quand le courant est contre le vent, la mer devient plus courte et plus creuse."],
            "q": "Le marnage est de 6 m. De combien l'eau est-elle montée après deux heures de flot ?",
            "a": "1/12 + 2/12 = 3/12, soit 1/4 de 6 m : 1,5 m.",
        },
        "meteo": {
            "t": "La météo",
            "p": ["L'échelle de {beaufort|Beaufort} classe le vent de 0 à 12 : force 4 = 11 à 16 nœuds, force 6 = 22 à 27 nœuds, force 8 = 34 à 40 nœuds (coup de vent). Au-delà de force 6, la navigation demande de l'expérience.",
                  "Un {anticyclone|anticyclone} est une zone de hautes pressions (au-dessus d'environ 1 013 hPa) : temps stable, vent faible. Une {depression|dépression} est une zone de basses pressions : nuages, pluie, vent plus fort. Dans l'hémisphère nord, le vent tourne autour d'un anticyclone dans le sens des aiguilles d'une montre, autour d'une dépression dans le sens inverse.",
                  "Avant de partir, on lit le {bulletin-meteo|bulletin météo} : vent moyen, {rafale|rafales}, état de la mer. Un {grain|grain} est un coup de vent bref accompagné de pluie ; l'{orage|orage} impose de rentrer.",
                  "Près des côtes, en été, la {brise-de-mer|brise de mer} souffle l'après-midi vers la terre ; la {brise-de-terre|brise de terre} souffle la nuit vers le large. La {houle|houle} est une vague longue venue de loin ; le {clapot|clapot}, une mer courte et désordonnée."],
            "q": "Le bulletin annonce « vent de force 6, rafales à 8 ». Convertissez la force 6 en nœuds et dites ce que signifie la force 8.",
            "a": "Force 6 : 22 à 27 nœuds. Force 8 : 34 à 40 nœuds, un coup de vent — à éviter pour un équipage débutant.",
        },
        "meteo-offshore": {
            "t": "La météo du large",
            "p": ["Au large, tout ce qui vous protégeait à la côte disparaît : plus de bulletin côtier toutes les trois heures à la VHF (la radio de bord à courte portée), plus de port où se réfugier avant la bascule du vent. Une traversée dure de trois à dix jours, parfois plus, et la prévision cesse d'être un service qu'on écoute pour devenir une ressource qu'on emporte, comme l'eau ou le gazole. Image concrète : avant de larguer, on remplit le bord de cartes de vent pour dix jours, et on sait déjà quand on ira les remplacer par de nouvelles. Une prévision vieillit vite : plus elle est ancienne, plus elle ment. Le travail du navigateur change de nature : il ne cherche plus « quel temps fera-t-il demain ? », il cherche « de quoi suis-je sûr, et jusqu'à quand ? ».",
                  "Le fichier GRIB est le véhicule de cette ressource : un fichier binaire très compact qui contient, pour chaque point d'une grille posée sur la carte, la valeur prévue du vent, de la pression, parfois des vagues, du courant ou des nuages, pour chaque pas de temps (toutes les trois ou six heures). On choisit une zone, par exemple vingt degrés sur vingt, une résolution, des paramètres et une échéance, c'est-à-dire jusqu'à quelle heure future on veut la prévision. Le poids dépend de ces choix : vent et pression sur trois jours tiennent en quelques dizaines de kilo-octets, vent, vagues et courant sur dix jours en quelques centaines. C'est ce poids qui décide si le fichier passe par un lien satellite lent. Chaque modèle se remet à jour par cycles, appelés « runs », quatre fois par jour pour les principaux : on télécharge le plus récent, et on note toujours son heure d'émission, car un GRIB sans heure ne sert à rien.",
                  "Un fichier GRIB n'est que la sortie d'un modèle, et il existe plusieurs modèles du globe. Chacun découpe l'atmosphère en une grille de carrés, son maillage : plus les carrés sont petits, plus le détail est fin. Le GFS américain (NOAA) a une maille de 25 kilomètres et prévoit jusqu'à seize jours, mais seuls les sept ou dix premiers sont fiables. L'IFS du centre européen ECMWF a une maille d'environ neuf kilomètres et une réputation de meilleure tenue sur dix jours. L'ICON allemand (DWD) a une maille de treize kilomètres et s'arrête vers sept jours et demi. Tous les trois ont des tendances connues : une maille large lisse les rafales et sous-estime le vent fort dans un couloir étroit, par exemple près d'un cap. Surtout, quand deux modèles divergent, ce n'est pas un problème : c'est une information. Comme deux amis qui donnent des routes différentes pour le même port, leur désaccord vous dit que l'atmosphère est instable ce jour-là, donc qu'il faut garder de la marge.",
                  "Les ensembles poussent cette idée plus loin : le modèle est lancé vingt à cinquante fois, avec de minuscules variations au départ, et chaque lancement s'appelle un membre. Si les membres restent groupés, la prévision est fiable ; s'ils s'écartent, elle ne l'est pas. Cette dispersion est la mesure de la confiance, et elle se lit sur un météogramme d'ensemble : une courbe par membre, dont l'épaisseur du faisceau grandit avec l'échéance. Attention au piège de la moyenne : si la moitié des membres fait passer la dépression au nord de votre route et l'autre moitié au sud, la moyenne annonce un vent modéré que personne ne vivra. C'est la route qui contourne une île en passant au milieu, sur les cailloux. Même le scénario médian peut mentir. On lit donc l'éventail, on repère le pire scénario plausible et on décide si le bateau et l'équipage le supportent.",
                  "Sur la carte de pression, il faut reconnaître les systèmes qui arrivent dans trente-six heures. Une dépression est un centre de basse pression, repéré à ses isobares (lignes d'égale pression, en hectopascals) serrées : plus elles sont proches, plus le vent est fort. Un front chaud la précède : le baromètre baisse, le ciel se voile de cirrus puis s'épaissit, la pluie s'installe, et le vent tourne vers la droite dans l'hémisphère nord. Le front froid la suit : une ligne de grains, un vent qui bascule brutalement et se renforce, puis un ciel clair et une pression qui remonte. Dans les zones tropicales, le tableau change : les alizés sont des vents réguliers de nord-est (au nord de l'équateur) ou de sud-est (au sud), de quinze à vingt-cinq nœuds, qu'on suit des jours durant. Ils se rejoignent dans la zone de convergence intertropicale, le pot-au-noir, une bande de calmes et de grains violents autour de 5° nord que l'on traverse au plus étroit.",
                  "Recevoir sa météo sans réseau est un art à part. En HF (ondes courtes, portée de milliers de milles), on capte gratuitement le weatherfax, des cartes diffusées en image par des stations comme Northwood ou Pinneberg : il faut un récepteur, un décodeur et de la patience, et les cartes sont des analyses, pas des fichiers qu'on peut zoomer. Par satellite Iridium, un téléphone ou un boîtier envoie et reçoit du courrier compressé : on demande un GRIB par mail à un serveur automatique, qui répond en quelques minutes, pour quelques euros le mégaoctet et un débit de modem des années 1990. Le courrier HF, lui, est très lent, mais il marche partout. Le NAVTEX est un récepteur qui imprime des avis de sécurité et des bulletins sur une fréquence fixe, mais sa portée n'excède guère deux à trois cents milles : au large, il se tait, et c'est un autre service par satellite, SafetyNET, qui diffuse les avis. Ce qui ne marche pas : compter sur la 4G au-delà de quelques milles, ou sur un seul moyen. On emporte deux sources, on les teste avant de partir, et on tient un journal de ce qu'elles ont annoncé."],
            "q": "Votre GRIB d'hier annonçait un vent de sud-ouest de 25 nœuds dans 48 heures. Ce matin, un second modèle annonce 40 nœuds à la même heure. Que faites-vous ?",
            "a": "On ne choisit pas l'un des deux au hasard et on ne fait pas la moyenne. Le désaccord est une information : l'atmosphère est instable. On vérifie l'heure d'émission des deux fichiers, on regarde l'ensemble pour estimer la dispersion, puis on prépare le bateau pour le scénario le plus dur (40 nœuds) : voiles réduites à l'avance, route éloignée de la zone, plan de repli.",
        },
        "meteo-lac": {
            "t": "La météo du lac",
            "p": [
                "Un lac n'a ni marée ni houle venue du large : la vague que l'on voit est celle que le vent fabrique sur place, et elle retombe presque aussitôt qu'il tombe. Le plan d'eau est étroit, souvent quatre ou cinq kilomètres de large, et des reliefs de mille mètres le bordent à deux kilomètres du rivage. Ce relief est un second moteur : il chauffe, il refroidit, il canalise le vent ou le coupe. Imaginez une baignoire entourée de murs : l'eau y reste plate ou s'agite d'un coup, selon ce que font les murs. Voilà pourquoi la prévision de la veille ne dit presque rien de l'après-midi. Elle donne le vent moyen d'une région, c'est-à-dire le type de journée qui s'annonce : vent établi, brise, ou orage. L'heure exacte et l'endroit précis, eux, se lisent sur place, au bord de l'eau.",
                "La brise est le moteur du lac. Une brise thermique est un vent né d'une différence de température. Le matin, l'eau et la terre sont à peu près à la même température et le lac est plat. Puis le soleil chauffe les pentes et la vallée bien plus vite que l'eau : l'air chaud y monte, et l'air plus frais du lac vient prendre sa place. C'est le vent de vallée, qui remonte vers les reliefs. Il se lève vers onze heures ou midi, culmine entre quinze et seize heures, souvent entre huit et quinze nœuds, puis tombe quand le soleil baisse. Le soir, le mouvement s'inverse parfois : l'air refroidi sur les pentes redescend vers l'eau, et sur le Léman on appelle joran celui qui dévale le Jura. Il faut le distinguer d'un vent de gradient, celui que dessine la carte de pression à grande échelle, comme la bise, le vent de nord-est qui souffle sur tout le lac pendant des heures, de jour comme de nuit. Le vent de gradient a une durée, la brise a un horaire : quand le premier est fort, il écrase la seconde.",
                "Les rives tordent le vent. Sous un cap, l'air est obligé de contourner la pointe et il se resserre, comme l'eau dans un tuyau d'arrosage que l'on pince : sur quelques centaines de mètres, le vent gagne parfois une force. Derrière une rive haute (falaise, forêt, ville), c'est l'inverse : le dévent est la zone, sous le vent d'un obstacle, où le vent est affaibli et désordonné. Elle s'étend sur dix à quinze fois la hauteur de l'obstacle, et un coteau de cent mètres peut mettre plus d'un kilomètre d'eau morte devant sa rive. Enfin la rafale de ravine : l'air froid des pentes coule comme de l'eau dans le lit d'un ravin et débouche d'un coup sur le lac. On la voit venir comme une tache sombre sur l'eau, puis elle arrive avec vingt degrés de direction et dix nœuds de plus. Avant d'approcher une rive, on cherche donc sur la carte les caps, les ravines et les vallées perpendiculaires à la rive.",
                "L'orage de fin d'après-midi naît de la chaleur et de l'humidité accumulées pendant la journée. L'air chaud monte très haut et forme un cumulonimbus, un nuage énorme qui peut dépasser dix kilomètres de hauteur. Sur un lac de montagne, il arrive souvent entre seize et dix-neuf heures, après une journée lourde. Trois signes se voient environ quarante minutes avant. Un : un cumulus qui grossit vers le haut comme une tour, dont la base devient sombre et le sommet s'aplatit en enclume. Deux : le vent tombe, l'air devient lourd, puis un vent frais et brutal arrive du nuage, parfois dans la direction opposée à la brise, avant la pluie. Trois : un grondement lointain ou des éclairs ; on compte les secondes entre l'éclair et le tonnerre, trois secondes valent un kilomètre. Dès le premier signe, on ne discute plus : cap sur le port, voiles réduites, gilets mis. Équipage assis, bas dans le bateau, loin du mât et des haubans. On ne tente pas de passer devant le nuage au large, et on ne se place pas sous le vent d'une falaise.",
                "La prévision qui sert vraiment combine un modèle et des yeux. AROME est le modèle de Météo-France à maille de 1,3 kilomètre : il découpe le pays en carrés de 1,3 kilomètre de côté, et recalcule plusieurs fois par jour. Il voit les grands reliefs, les vallées, le principe de la brise et le moment où un orage se forme. Il ne voit pas un cap de trois cents mètres, une ravine, le dévent d'un rideau d'arbres. Aucun modèle ne résout le vent à cinq cents mètres : à cette échelle, c'est le local qui décide. On complète donc avec les stations, des anémomètres posés au bord de l'eau, qui donnent le vent mesuré toutes les dix minutes. On regarde les webcams des ports, qui montrent l'état de l'eau. On appelle le club ou la capitainerie, et l'on interroge les voileux du coin, ceux qui naviguent ici depuis vingt ans : ils savent ce qu'aucune carte ne dit. On croise toujours au moins trois sources, avant de charger le bateau.",
                "Décider, c'est choisir entre trois réponses. Sortir : le bulletin, les stations et le ciel racontent la même histoire, et aucun orage n'est annoncé. Raccourcir : un doute persiste, par exemple un cumulus qui bourgeonne sur la crête avant midi ; on reste près du port, on tire des bords courts, et l'on fixe l'heure de retour avant de partir, pas quand on est fatigué. Rentrer : le premier signe d'orage, ou un vent établi au-dessus de la limite que l'on s'est donnée. Reste l'heure du regard. Jusqu'à la mise à l'eau, on regarde l'écran : il a vingt à trente minutes de retard, mais il prépare la journée. À partir du moment où l'on est sur l'eau, surtout après quinze heures, le ciel décide, pas le téléphone : le ciel est en direct. On lève la tête toutes les dix minutes, comme on regarde le compas.",
            ],
            "q": "Vous naviguez à 16 h 10 sur un lac de montagne. Le bulletin annonçait un thermique de dix nœuds et un risque d'orage faible. Le vent tombe d'un coup, l'air devient lourd, et un cumulus au-dessus de la crête s'est élevé en tour sombre. Que faites-vous, et pourquoi tout de suite ?",
            "a": "On rentre immédiatement. Le vent qui tombe, l'air lourd et le cumulus qui monte en tour sont les signes qui précèdent l'orage d'environ quarante minutes : c'est le moment d'agir, pas d'attendre le tonnerre. On réduit la toile, on met les gilets, on met l'équipage assis et bas, loin du mât, et l'on fait cap sur le port. Le bulletin a annoncé un risque faible, mais il donne une moyenne sur la région : le ciel, lui, est en direct.",
        },
        "meteo-cotier": {
            "t": "La météo côtière",
            "p": ["Le bulletin côtier est le texte que Météo-France publie pour la bande de mer jusqu'à 20 milles de la côte. On le lit sur le site, on l'entend à la VHF (la radio de bord), et le NAVTEX, un récepteur qui imprime les avis maritimes, le reçoit sans ligne téléphonique. Il donne, pour les 24 heures à venir, le vent moyen en force Beaufort, la mer, la visibilité et la tendance. Ce qu'il dit : une moyenne sur une zone de plusieurs dizaines de milles de côte. Ce qu'il tait : le vent dans votre baie, l'heure exacte d'un grain, la mer sur un seuil de marée. C'est un peu la température moyenne d'un pays : elle ne dit pas s'il fait froid à votre porte. On recoupe donc : le bulletin du matin avec celui de la veille, le ciel que l'on voit, un second site, et la VHF pendant la sortie, qui annonce les avis de coup de vent dès qu'ils tombent. Un bulletin à force 5 peut cacher force 7 au fond d'un goulet.",
                  "Le courant de marée est le fleuve d'eau que la marée pousse le long de la côte. Quand il porte dans le même sens que le vent, la mer s'étire et s'aplatit. Quand il va contre le vent, il freine le pied de chaque vague, qui se dresse : la mer devient courte et creuse, et le clapot, cette mer courte et désordonnée, peut casser un bateau qui l'attaque trop vite. Imaginez un tapis roulant qui avance vers vous : plus il va vite, plus vos pas deviennent heurtés. La passe, un chenal étroit entre deux îles ou deux bancs, et le seuil ou la barre, un fond de sable ou de roche peu profond devant une entrée de port, sont les pires endroits : l'eau s'y concentre, et la houle y lève et déferle, surtout au jusant, quand le courant sort contre la houle qui entre. On passe à l'étale, le moment où le courant s'arrête, ou avec le courant favorable, et jamais contre le vent et la houle à la fois.",
                  "La côte fabrique son vent. La brise de mer naît de la différence de chaleur : l'après-midi, la terre chauffe, l'air chaud y monte, et l'air frais de la mer vient le remplacer, parfois à 10 ou 15 nœuds. Elle se lève vers midi et tombe le soir. La nuit, la terre refroidit plus vite que l'eau et le mouvement s'inverse : c'est la brise de terre, plus faible. Derrière une falaise ou une côte haute, le dévent, la zone où le relief coupe le vent, laisse un calme trompeur et des remous sur une distance de plusieurs fois la hauteur de l'obstacle. Entre deux caps, ou dans un goulet, le vent est comprimé comme l'eau dans un tuyau d'arrosage que l'on pince, et gagne souvent une force. À la pointe d'un cap, il contourne le relief en accélérant, avec des rafales, puis tombe de l'autre côté. On voit ces zones à la couleur de l'eau : plus sombre là où il souffle.",
                  "Le brouillard se forme quand l'air chaud et humide passe sur une eau plus froide : sa vapeur d'eau se condense en gouttelettes, comme la buée sur une vitre froide. Au printemps et au début de l'été, c'est le brouillard d'advection, qui arrive avec le vent et peut durer des jours. Par nuit claire et calme, c'est le brouillard de rayonnement, qui naît sur la terre refroidie, dans un estuaire ou un port, et se lève avec le soleil. Les signes : vent faible, air très humide, température de l'air presque égale à celle de l'eau, un bulletin qui annonce de la brume ou une visibilité réduite. À bord, on agit avant de ne plus voir. On allume les feux, on enfile les gilets, on ralentit, on poste une vigie à l'avant qui ne parle pas à l'équipage, et on émet le signal sonore du voilier en route : un son long suivi de deux sons brefs, toutes les deux minutes. On note la position au GPS, on sort des chenaux où passent les cargos, et si la visibilité tombe à quelques longueurs de bateau, on mouille à l'écart.",
                  "La vague se décrit par trois chiffres. La hauteur : de la crête au creux. La période : le nombre de secondes entre deux crêtes. La direction : d'où elle vient. La période change tout. Une vague d'un mètre cinquante avec une période de 12 secondes est une houle longue : le bateau monte et descend, doucement. La même hauteur avec 5 secondes de période est un clapot court, qui frappe la coque toutes les cinq secondes, secoue l'équipage et fait taper le bateau. À hauteur égale, la houle longue porte aussi beaucoup plus d'énergie : sur un petit fond, elle se dresse et déferle avec une force bien plus grande. La vague de travers fait rouler le bateau, et une déferlante peut le coucher : on change de cap pour la prendre à 45 degrés. La vague de dos pousse le bateau, qui surfe : la barre durcit, le bateau peut partir en travers, ou empanner sans prévenir. On réduit la toile, on tient la barre fermement et on garde la vitesse sous contrôle.",
                  "La dépression qui arrive s'annonce par la pression. Le baromètre mesure la pression de l'air en hectopascals, hPa. Une baisse lente, un hPa par heure, annonce un vent qui se lève ; six hPa en trois heures, un coup de vent proche. L'ordre des signes est presque toujours le même. D'abord une houle longue venue de loin, avant tout vent. Puis de fins nuages blancs en haut du ciel, les cirrus, puis un ciel voilé qui fait un halo autour du soleil. Puis le ciel s'épaissit et s'abaisse, le baromètre plonge, la pluie arrive, et le vent tourne. Entre deux perturbations, la fenêtre météo est le temps calme qui permet de rentrer ou de passer un cap. Elle se mesure d'avance, avec le bulletin. Le port de refuge se décide avant de partir, par temps clair, pas dans la pluie : on le note, on sait quelle est sa passe, à quelle heure de marée elle se prend, et de quel vent il est protégé. Quand la houle longue arrive et que le baromètre baisse, on ne discute plus : on y va.",
                  ],
            "q": "Vous naviguez en baie. Le bulletin donne du vent d'ouest force 4. En trois heures, la pression passe de 1 018 à 1 012 hPa, et une houle longue arrive du sud-ouest. Votre port de refuge s'ouvre par une passe face à l'ouest, et la mer descend (jusant). Que faites-vous, et pourquoi ?",
            "a": "Six hPa en trois heures : un coup de vent est proche, et la houle longue qui précède le vent le confirme. On rentre tout de suite, avant que le vent n'ait grossi la mer. La passe est face à l'ouest et le jusant sort contre la houle : c'est le pire moment, une mer creuse qui déferle. On calcule donc l'arrivée pour l'étale ou le début du flot ; si on ne peut pas, on choisit un autre refuge, abrité de l'ouest, décidé d'avance.",
        },
        "meteo-regate": {
            "t": "La météo de régate",
            "p": ["Le vent de l'eau n'est pas celui du modèle. Le modèle, c'est le calcul d'un ordinateur sur une grille de plusieurs kilomètres : il donne une moyenne, pas le vent qui souffle sous votre étrave. Sur l'eau, on lit donc le plan d'eau, la zone où l'on court. Trois sources se recoupent. Le mât et le fanion, un petit ruban fixé en tête de mât, qui montrent d'où vient le vent à cet instant. La risée, une zone où le vent est plus fort : elle se voit comme une tache sombre sur l'eau, là où la surface est plus rugueuse, alors que l'eau plus claire et plus lisse annonce un vent faible. Et les autres bateaux : une voile qui gîte soudain, un concurrent qui accélère au loin, c'est une information gratuite. Avant le premier signal, on tire des bords d'essai et on note le cap au plus près de chaque bord, avec la boussole. C'est votre mesure du jour, bien plus fiable que n'importe quel site.",
                  "Le vent ne souffle jamais droit comme une règle : il tourne. Une oscillation est un va-et-vient régulier autour d'une direction moyenne, par exemple dix degrés à droite puis dix à gauche, toutes les cinq à dix minutes. Une bascule persistante est un changement durable : le vent tourne et ne revient pas. Ce n'est pas la même chose, et on ne la joue pas de la même façon. Pour une oscillation, on vire de bord quand le vent vous fait perdre : on est « refusé » sur un bord, et le bord opposé devient meilleur. Pour une bascule persistante, on va du côté d'où le vent tourne, car c'est là qu'il arrivera le premier. Le côté favorisé de la ligne ou du parcours est celui qui se rapproche de la marque au vent. Imaginez un escalier : chaque fois que l'on prend le bon bord, on monte une marche de plus sur les autres. Choisir un bord, c'est gagner ces marches, et perdre les autres si l'on se trompe.",
                  "La côte, les arbres et les bâtiments tordent le vent. Le dévent est la zone sous le vent d'un obstacle, où le vent est affaibli et désordonné, sur une distance qui peut atteindre dix fois la hauteur de l'obstacle. Une falaise, une rangée de peupliers, un hangar ou la coque d'un cargo : on évite d'y passer. À l'inverse, le vent s'accélère quand il est canalisé : entre deux îles, dans l'axe d'une vallée, au bout d'une digue, comme l'eau d'un tuyau que l'on pince. Un effet de rive est un changement de vent près de la côte, par l'échauffement de la terre et par le frottement, qui freine l'air au sol. Le vent y tourne souvent d'une vingtaine de degrés. Enfin le refus de la côte, c'est le vent qui se dérobe quand on s'approche trop près : on s'y fait piéger, et l'on regarde les autres passer. On étudie le relief sur la carte la veille, puis on le confirme sur l'eau pendant l'échauffement.",
                  "La prévision de la veille au soir prépare la journée. On choisit une source de confiance, souvent le bulletin du service météo officiel, et un modèle à maille fine, qui découpe la région en carrés de quelques kilomètres, plutôt que celui du monde entier. On relit trois fois : la veille vers vingt heures, le matin au réveil, puis une dernière fois une heure avant la mise à l'eau. Si les trois lectures s'accordent, la prévision est fiable ; si elles se contredisent, on garde les deux scénarios. Au briefing du matin, on ne retient que cinq choses : la direction du vent, sa force moyenne et ses rafales, l'heure où il doit changer, la marée, et l'heure où le grain ou l'orage peuvent arriver. Le reste est du bruit. On note ces cinq lignes sur le carnet, de la même façon chaque jour, pour que la comparaison avec la réalité soit possible un peu plus tard.",
                  "Le ciel est un instrument de mesure gratuit. Le cumulus est le nuage blanc aux contours nets, en forme de chou-fleur : il se forme par l'air chaud qui monte, et le vent qui descend sous lui est souvent plus fort que le vent de la veille. Sous un cumulus, on trouve une risée, que l'on voit arriver en regardant la tache sombre sur l'eau. Les cumulus alignés en rue, comme des routes, signalent un vent bien établi dans leur direction. Un rouleau est un long nuage cylindrique sous un front de grain : il est le signe qu'un coup de vent arrive. Le grain, ce nuage sombre qui traîne un rideau de pluie, apporte un vent plus fort, avec une bascule brutale dans les minutes qui précèdent la pluie. Un nuage qui grossit à vue d'œil vers le haut annonce l'orage : on ne discute pas, on rentre. On regarde le ciel toutes les dix minutes, comme on regarde le compas.",
                  "Le jour J, on décide avec une grille écrite avant le départ. Pas de décision prise à chaud, quand on est fatigué et que le départ approche. La grille tient en quatre lignes. Le plan A : le côté du parcours que l'on veut jouer, avec la raison. Le plan B : ce que l'on fait si le plan A est faux. Le signal qui fait changer d'avis : un fait précis et mesurable, par exemple « si le vent tourne de plus de quinze degrés à gauche pendant dix minutes, on passe au plan B ». Et la limite de sécurité : la force de vent au-delà de laquelle on rentre. Après la course, on remplit le carnet météo : ce qui était prévu, ce qui s'est passé, le plan joué, et ce que l'on ferait autrement. Une régate sans carnet n'apprend rien ; avec vingt carnets, on connaît son plan d'eau mieux que n'importe quel modèle."],
            "q": "Vous êtes sur la ligne de départ. Le vent oscille de dix degrés autour de 230°, toutes les sept minutes. Il vient de passer à 240°, et le vent moyen du matin était à 230°. Quelle est la première chose que vous faites, et à quel moment décidez-vous de changer de plan ?",
            "a": "On compare avec la moyenne : 240° est dix degrés à droite, donc la fin d'une oscillation, pas une bascule. On n'abandonne pas son plan A pour ça. Le signal qui fait changer d'avis est fixé d'avance : si le vent reste à 240° plus de dix minutes, sans revenir vers 230°, ce n'est plus une oscillation mais une bascule persistante, et on passe au plan B en allant du côté d'où le vent tourne.",
        },
        "balisage": {
            "t": "Balisage et feux",
            "p": ["Le balisage guide et prévient des dangers. En Europe, on suit le système AISM/IALA, région A. Les marques latérales bordent un chenal ; on les décrit dans le sens conventionnel, quand on entre dans un port en venant du large.",
                  "Marque de bâbord : rouge, cylindrique (on la laisse à bâbord). Marque de tribord : verte, conique (on la laisse à tribord). En rentrant, on voit donc rouge à gauche et vert à droite ; en sortant, c'est l'inverse.",
                  "Une marque cardinale porte le nom du côté où se trouve l'eau saine : une cardinale Nord se passe au nord d'elle. Nord : noire au-dessus, jaune en dessous ; Sud : jaune au-dessus, noire en dessous ; Est : noir-jaune-noir ; Ouest : jaune-noir-jaune.",
                  "Une {bouee|bouée} noire à bandes rouges marque un danger isolé (on l'évite largement) ; une bouée à bandes verticales rouges et blanches, des eaux saines ; une marque jaune, une zone spéciale.",
                  "De nuit, un voilier faisant route à la voile porte un feu rouge à bâbord, un feu vert à tribord et un feu blanc à l'arrière ; s'il mesure moins de 20 mètres, il peut les réunir en un seul fanal tricolore en tête de mât. Dès qu'il avance au moteur, même voiles hissées, il porte les feux d'un navire à moteur : fanal tricolore éteint, il montre ses feux de côté, son feu de poupe et un « feu de tête de mât », un feu blanc dirigé vers l'avant (secteur de 225°) qui n'est pas forcément tout en haut du mât. Sous 12 mètres, un feu blanc visible sur tout l'horizon peut remplacer le feu de tête de mât et le feu de poupe ; les feux de côté restent allumés."],
            "q": "Vous rentrez au port, venant du large, et voyez une bouée rouge cylindrique. De quel côté la laissez-vous ?",
            "a": "À bâbord (rouge à gauche en entrant).",
        },
        "abordage": {
            "t": "Éviter l'abordage en mer (RIPAM / COLREG)",
            "p": ["Le RIPAM (en anglais COLREG) est le règlement international de 1972 pour prévenir les abordages en mer. Il s'applique à tous les navires, voiliers compris ; pendant une régate, ce sont les règles de course qui régissent les concurrents entre eux (chapitres 9 à 11).",
                  "Trois devoirs précèdent toute règle de priorité : veiller (règle 5), reconnaître le risque d'abordage — si le relèvement d'un navire qui approche ne change pas, le risque existe (règle 7) — et agir tôt et franchement (règle 8).",
                  "Retenez deux rôles : le navire qui doit s'écarter manœuvre tôt et nettement ; l'autre conserve cap et vitesse tant que le premier agit.",
                  "En résumé, à voile : vent de bords différents, c'est celui qui reçoit le vent par bâbord qui s'écarte ; du même bord, celui qui est au vent s'écarte ; qui rattrape s'écarte ; un bateau à moteur s'écarte d'un voilier."],
            "q": "Deux voiliers se croisent en mer, hors régate. Le premier reçoit le vent par tribord, le second par bâbord. Lequel s'écarte, et selon quelle règle ?",
            "a": "Celui qui reçoit le vent par bâbord s'écarte (COLREG 12 a) i)).",
        },
        "depart": {
            "t": "Régate : le départ et le parcours",
            "p": ["Une régate est organisée par le {comite-de-course|comité de course}, qui installe depuis son {bateau-comite|bateau} la {ligne-de-depart|ligne de départ} : l'espace entre le bateau comité et une {marque-de-depart|marque de départ} (une bouée). Avant le {signal-de-depart|signal de départ}, on reste du côté « pré-départ » de la ligne.",
                  "Si, au signal, une partie de la coque d'un bateau est du côté parcours de la ligne, c'est un {faux-depart|faux départ} : il doit revenir et repartir. Si le comité ne peut pas identifier les fautifs, il peut signaler un {rappel-general|rappel général}. Attention : sous pavillon U ou pavillon noir (RRS 30.3 et 30.4), il n'y a pas de rappel individuel ; un bateau identifié avec une partie de sa coque, pendant la dernière minute, dans le triangle formé par les extrémités de la ligne et la première marque est disqualifié sans instruction, et revenir n'y change rien. Si le départ est redonné, cette disqualification tombe sous pavillon U, mais pas sous pavillon noir.",
                  "Le {parcours|parcours}, décrit dans les instructions de course, enchaîne en général : départ, remontée jusqu'à la {bouee-au-vent|bouée au vent}, descente vers la {bouee-sous-le-vent|bouée sous le vent} ou une {porte|porte}, parfois plusieurs tours, puis {arrivee|arrivée} sur la {ligne-d-arrivee|ligne d'arrivée}."],
            "q": "À votre départ, le comité hisse le pavillon X avec un son. Que signifie-t-il pour vous, et que faites-vous ?",
            "a": "C'est un rappel individuel (RRS 29) : au moins un bateau doit revenir, pas forcément le vôtre. Il vous concerne si, au signal, une partie de votre coque était du côté parcours, ou si vous devez encore respecter la règle 30.1 (pavillon I). Dans ce cas, vous revenez jusqu'à avoir toute la coque du côté pré-départ (en passant par un prolongement de la ligne si la règle 30.1 s'applique), puis vous franchissez la ligne ; tant que vous ne l'avez pas fait, vous n'avez pas pris le départ.",
        },
        "priorites": {
            "t": "Régate : les priorités",
            "p": ["En régate, la partie 2 des {regles-de-course|règles de course} dit qui doit s'écarter de qui. Deux notions suffisent pour la lire : l'amure (chapitre 2) et l'engagement. Un bateau est « derrière » l'autre quand sa coque est entièrement en arrière d'une ligne perpendiculaire à l'axe de l'autre, passant par le point le plus arrière de celui-ci ; sinon, les bateaux sont engagés.",
                  "On lit les règles dans l'ordre : amures opposées (10) ; même amure, engagés (11) ou non engagés (12). Le virement de bord (13) passe en premier. Les règles 14 à 17 limitent les droits que donnent les règles 10 à 13.",
                  "Un bateau qui a la {priorite|priorité} peut garder sa route, mais ne doit pas la changer sans laisser à l'autre la place de s'écarter. Si l'on pense qu'une règle a été enfreinte, on peut la signaler : c'est la {protestation|protestation}."],
            "q": "A est tribord amures, B bâbord amures ; leurs routes convergent. B voit qu'A ne change pas de route. Qui s'écarte, selon quelle règle ? Que doit faire A s'il voit que B ne s'écarte pas ?",
            "a": "B s'écarte (RRS 10). A, bien que prioritaire, doit éviter le contact dès qu'il est clair que B ne s'écarte pas (RRS 14).",
        },
        "marques": {
            "t": "Régate : marques, obstacles et pénalités",
            "p": ["Aux marques, le jeu se resserre. La zone est le cercle de trois longueurs de coque autour de la marque. Quand deux bateaux doivent laisser la marque du même côté et que l'un est dans la zone, la règle 18 s'applique.",
                  "La place à la marque, c'est la place de naviguer jusqu'à la marque, puis de la contourner du côté requis. Les obstacles (rocher, bateau au mouillage…) ont leurs règles propres (19 et 20).",
                  "Un bateau qui pense avoir enfreint une règle peut s'exonérer sur l'eau, sans attendre : il effectue une {penalite|pénalité} de deux {tour-de-penalite|tours} (un seul pour la règle 31). Sinon, l'autre bateau peut protester et un {jury|jury} tranche après la course.",
                  "Quelle que soit la règle, l'esprit sportif prime : on ne gagne pas en trichant."],
            "q": "Deux bateaux engagés arrivent à une marque à laisser à bâbord ; A est à l'intérieur, B à l'extérieur, et l'un d'eux est dans la zone. Qui doit donner la place à la marque ?",
            "a": "B, le bateau extérieur, donne à A, intérieur, la place à la marque (RRS 18).",
        },
        "securite": {
            "t": "Sécurité en mer",
            "p": ["Avant de partir : lire le {bulletin-meteo|bulletin météo}, vérifier le matériel, donner l'heure de retour prévue à un proche. À bord, chaque personne a un gilet de sauvetage adapté, que l'on porte dès que les conditions l'imposent.",
                  "Trois niveaux d'appel à la VHF, sur le canal 16 (veille de détresse) : MAYDAY (dit trois fois) pour un danger grave et imminent ; PAN PAN pour une urgence sans danger immédiat ; SÉCURITÉ pour un avertissement de navigation ou de météo.",
                  "En France, les secours en mer sont coordonnés par les CROSS, joignables sur le canal 16 ou, depuis un téléphone portable, au 196.",
                  "{homme-a-la-mer|Homme à la mer} : crier « homme à la mer », lui lancer une bouée, désigner une personne qui ne le quitte jamais des yeux, puis lancer l'alerte. Il existe plusieurs méthodes de récupération : apprenez-en une en pratique, avec un moniteur."],
            "q": "Quand utilise-t-on MAYDAY, et quand PAN PAN ?",
            "a": "MAYDAY : danger grave et imminent pour une personne ou le bateau. PAN PAN : urgence sans danger immédiat, par exemple une avarie dont on maîtrise la situation.",
        },
    },
    "revision": [
        ("Vous faites route au 270° (plein ouest) avec un vent du nord. Quelle allure, quelle amure ?", "Le nord est à votre droite : le vent arrive par tribord, perpendiculairement — c'est le travers, tribord amures."),
        ("Le marnage est de 8 m. De combien l'eau monte-t-elle pendant la troisième heure du flot ?", "3/12 de 8 m = 2 m."),
        ("Deux voiliers sont sur la même amure ; A est au vent de B. Qui s'écarte, en mer hors course puis en régate ?", "A, dans les deux cas : COLREG 12 a) ii) en mer, RRS 11 en régate (bateaux engagés)."),
        ("Quelle marque latérale laisse-t-on à tribord en entrant au port ? Et que dit-on à la VHF pour un danger grave et imminent ?", "La verte, conique. « MAYDAY », trois fois, sur le canal 16."),
    ],
}

TEXTES["en"] = {
    "titre": "Sailing theory course",
    "desc": "A free sailing theory course in {n} chapters: vocabulary, points of sail, course, tides, weather, buoyage, COLREG and the Racing Rules of Sailing (RRS 2025-2028), with worked exercises.",
    "h1": "Sailing theory course",
    "intro": "A complete, free course from the vocabulary of the boat to the basic notions of a coastal licence, in {n} chapters. Each chapter assumes only the previous ones: read them in order. Every rule is cited by its exact number and title, with what it requires; each chapter ends with a corrected exercise, and the course with four review questions. No sign-up is asked.",
    "sommaire": "Contents — {n} chapters", "chap": "Chapter", "regles": "Rules cited", "exo": "Exercise", "corr": "Answer",
    "haut": "↑ Contents", "rev": "Course review", "rev_intro": "Four questions covering the whole course.", "schema": "Diagrams",
    "note": "Sources: Racing Rules of Sailing 2025-2028 (World Sailing, {lien}); COLREG 1972 (IMO), titles as in the official English text; IALA buoyage, region A. These summaries do not replace the texts, which prevail; special cases are not covered, and the course replaces neither practical training nor the exam.",
    "regles_texte": {
        "rrs:10": "When boats are on opposite tacks, a port-tack boat keeps clear of a starboard-tack boat.",
        "rrs:11": "When boats are on the same tack and overlapped, a windward boat keeps clear of a leeward boat.",
        "rrs:12": "When boats are on the same tack and not overlapped, a boat clear astern keeps clear of a boat clear ahead.",
        "rrs:13": "After a boat passes head to wind, she keeps clear of other boats until she is on a close-hauled course; during that time rules 10, 11 and 12 do not apply to her.",
        "rrs:14": "A boat avoids contact with another boat if reasonably possible; even with right of way, she must act as soon as it is clear that the other boat is not keeping clear.",
        "rrs:15": "When a boat acquires right of way, she first gives the other boat room to keep clear, unless she acquires it through the other boat's actions.",
        "rrs:16": "When a right-of-way boat changes course, she gives the other boat room to keep clear.",
        "rrs:17": "If a boat clear astern becomes overlapped within two hull lengths to leeward of a boat on the same tack, she must not sail above her proper course, unless she promptly sails astern of the other boat.",
        "rrs:18": "When boats must leave a mark on the same side and one of them is in the zone (three hull lengths), the outside boat, if they are overlapped, gives the inside boat mark-room.",
        "rrs:19": "When overlapped boats pass an obstruction, the outside boat gives the inside boat room to pass between her and the obstruction.",
        "rrs:20": "A boat approaching an obstruction may hail for room to tack; the hailed boat either tacks at once or replies “You tack”, and then gives that room.",
        "rrs:44": "A boat that may have broken a rule of Part 2 or rule 31 may exonerate herself by promptly taking a Two-Turns Penalty (each turn includes one tack and one gybe) after clearing other boats; one turn is enough for rule 31; if she caused serious damage or gained a significant advantage, her penalty is to retire.",
        "rrs:2": "Boats and their owners compete under recognized principles of sportsmanship and fair play; a boat is penalized under this rule only if it is clearly established that she broke them.",
        "rrs:1": "A boat or competitor gives all possible help to any person or vessel in danger.",
        "rrs:26": "The start follows a sequence of signals: warning five minutes before the starting signal (unless the notice of race or sailing instructions state another time), preparatory four minutes before, preparatory flag removed one minute before, start at zero; times are taken from the visual signals, not the sound.",
        "rrs:29": "If at a boat's starting signal any part of her hull is on the course side of the line, or a boat must comply with rule 30.1, the committee displays flag X with one sound (individual recall), except when rule 30.3 or 30.4 applies. If it cannot identify the boats at fault, or there has been an error in the starting procedure, it may signal a general recall (First Substitute with two sounds).",
        "rrs:30": "When flag I has been displayed, a boat with any part of her hull on the course side of the starting line or one of its extensions during the last minute before her starting signal must, before starting, sail across an extension of the line until her hull is completely on the pre-start side (rule 30.1).",
        "rrs:28": "A boat starts, sails the course described in the sailing instructions, and finishes.",
        "rrs:31": "While racing, a boat does not touch a starting mark before starting, a mark that begins, bounds or ends the leg she is sailing, or a finishing mark after finishing.",
        "col:5": "Every vessel at all times maintains a proper look-out by sight and hearing and by all available means.",
        "col:7": "A vessel uses all available means to determine whether risk of collision exists; in case of doubt such risk is deemed to exist, notably if the bearing of an approaching vessel does not appreciably change.",
        "col:8": "Action to avoid collision is positive, made in ample time and large enough to be readily apparent to the other vessel; a succession of small alterations is avoided.",
        "col:12": "Two sailing vessels: when each has the wind on a different side, the one with the wind on the port side keeps out of the way of the other; when both have it on the same side, the windward vessel keeps out of the way of the leeward vessel.",
        "col:13": "Any vessel overtaking another keeps out of the way of the vessel being overtaken; a vessel is overtaking when coming up from more than 22.5 degrees abaft the other's beam.",
        "col:14": "Two power-driven vessels meeting head-on each alter course to starboard and pass port side to port side.",
        "col:15": "Two power-driven vessels crossing: the vessel which has the other on her starboard side keeps out of the way and, if possible, avoids crossing ahead of her.",
        "col:16": "The vessel required to keep out of the way acts as early as possible and substantially, to keep well clear.",
        "col:17": "The vessel not required to keep out of the way keeps her course and speed; she may act as soon as it is apparent that the other is not keeping clear, and must do so if collision can no longer be avoided by the other's action alone.",
        "col:18": "A power-driven vessel underway keeps out of the way of a sailing vessel (and of a vessel not under command, restricted in her ability to manoeuvre, or fishing).",
        "col:25": "A sailing vessel underway shows sidelights (red to port, green to starboard) and a white sternlight.",
    },
    "ch": {
        "vocabulaire": {
            "t": "The boat and its vocabulary",
            "p": ["A sailboat is described by its parts. The {coque|hull} is the body of the boat; the {etrave|bow} is its front, the {etambot|stern} its back. The {pont|deck} covers it, and the {cockpit|cockpit} is where you sit to steer.",
                  "Looking forward, {babord|port} is on the left (red light at night) and {tribord|starboard} on the right (green light).",
                  "The {mat|mast} carries the sails: the {grand-voile|mainsail}, attached to the mast and to the {bome|boom}, and at the front the {foc|jib} or the {genois|genoa}. They are hoisted with {drisse|halyards} and trimmed with {ecoute|sheets}. On board, a rope is called a {bout|line}.",
                  "Underwater, the {quille|keel} limits leeway and its {lest|ballast} rights the boat; the {safran|rudder}, moved by the {barre|tiller or wheel}, steers it."],
            "q": "You are steering, looking toward the bow. Which side is starboard, and what colour of light is there at night?",
            "a": "The right; the starboard light is green (port, on the left, carries the red light).",
        },
        "vent": {
            "t": "The wind and the points of sail",
            "p": ["The wind is named after where it comes from: a north wind blows toward the south. The side it comes from is the {au-vent|windward} side; the opposite side is {sous-le-vent|leeward}.",
                  "A sailboat cannot sail straight into the wind: on each side of that direction, over about 45 degrees, lies the {zone-de-non-vent|no-go zone}. It sails in all other directions, called {allure|points of sail}.",
                  "From closest to the wind to farthest: {pres|close-hauled} (about 45° from the wind), the {bon-plein|close reach}, the {travers|beam reach} (90°), the {largue|broad reach} (about 120° to 135°) and the {vent-arriere|run} (180°).",
                  "The tack says which side the wind comes from: {tribord-amures|starboard tack} if it comes over the right side of the boat, {babord-amures|port tack} over the left.",
                  "On board you feel the {vent-apparent|apparent wind}, the sum of the {vent-reel|true wind} and the wind created by the boat's motion; it seems to come more from ahead than the true wind."],
            "q": "The wind comes from the right, perpendicular to the boat's axis. Which point of sail, which tack?",
            "a": "A beam reach, starboard tack (the wind comes over the starboard side).",
        },
        "manoeuvres": {
            "t": "Trimming the sails and manoeuvring",
            "p": ["Sails are set according to the point of sail: you {border|sheet in} (pull the sheet) to go toward the wind, you {choquer|ease} (let it out) to go away from it. A sail that {faseyer|flaps} is eased too much.",
                  "To change direction: to {lofer|luff up} is to turn toward the wind; to {abattre|bear away} is to turn away from it.",
                  "To {virer|tack} is to bring the bow through the wind; the crew is warned with “{pare-a-virer|ready about}”. To {empanner|gybe} is to bring the stern through the wind: the boom swings across the boat, which is dangerous; you call “{pare-a-empanner|ready to gybe}” and heed {attention-a-la-bome|mind the boom}.",
                  "When the wind rises, the boat {gite|heels} more: you ease the sheets, luff gently, or {prendre-un-ris|reef}, that is, reduce the area of the mainsail."],
            "q": "The wind is rising and the boat heels too much. Name two actions to relieve it.",
            "a": "Ease the sheets (especially the mainsail) and take a reef; you can also luff up a little so the sails pull less.",
        },
        "cap": {
            "t": "Course, distance and chart",
            "p": ["The {cap|heading} is the direction of the boat, in degrees from 0 to 360 from north: 090° is due east, 180° due south, 270° due west.",
                  "The {noeud-vitesse|knot} is the unit of speed: one nautical mile per hour. A mile is 1,852 metres, one minute of latitude, read on the chart's vertical scale. Distance = speed × time.",
                  "The compass gives the compass heading. Corrected for deviation (specific to the boat) it gives the magnetic heading; corrected for variation (the gap between magnetic and true north, given on the chart) it gives the true heading, the direction of the boat's fore-and-aft axis relative to true north. To reach a point, you plot on the chart the course to make good over the ground; from it you work out the true heading to steer, allowing for the current and for leeway. West variation counts as negative: true = magnetic + variation.",
                  "The wind pushes the boat sideways, away from the direction it is pointing: that is {derive|leeway}; the path followed relative to the water is called the course through the water. The current moves the body of water itself, and the boat with it. Combining the course through the water with the current, each with its direction and speed, gives the {route-fond|course over the ground}, the route actually followed over the seabed, which may differ from the heading."],
            "q": "You sail at 6 knots. How long does it take to cover 15 miles?",
            "a": "15 ÷ 6 = 2.5 hours, i.e. 2 h 30.",
        },
        "marees": {
            "t": "Tides and currents",
            "p": ["The {maree|tide} is the rise and fall of the sea, about twice a day. The sea rises during the {flot|flood} up to {pleine-mer|high water}, then falls during the {jusant|ebb} to {basse-mer|low water}. About six hours pass between high and low water.",
                  "The {marnage|tidal range} is the height difference between high and low water. At {etale|slack water}, at the turn, there is almost no tidal {courant|current}.",
                  "The rule of twelfths estimates the height during the tide: of the range, the water rises 1/12 in the first hour, 2/12 in the second, 3/12 in the third, 3/12 in the fourth, 2/12 in the fifth, 1/12 in the sixth.",
                  "The tidal current carries the boat: fair, it helps; foul, it slows. When current runs against wind, the sea becomes shorter and steeper."],
            "q": "The tidal range is 6 m. How far has the water risen after two hours of flood?",
            "a": "1/12 + 2/12 = 3/12, i.e. 1/4 of 6 m: 1.5 m.",
        },
        "meteo": {
            "t": "Weather",
            "p": ["The {beaufort|Beaufort} scale ranks wind from 0 to 12: force 4 = 11 to 16 knots, force 6 = 22 to 27 knots, force 8 = 34 to 40 knots (gale). Beyond force 6, sailing takes experience.",
                  "An {anticyclone|anticyclone} is a high-pressure area (above about 1,013 hPa): stable weather, light wind. A {depression|depression} is a low-pressure area: clouds, rain, stronger wind. In the northern hemisphere, the wind circles clockwise around a high and anticlockwise around a low.",
                  "Before leaving, read the {bulletin-meteo|weather forecast}: mean wind, {rafale|gusts}, sea state. A {grain|squall} is a brief burst of wind with rain; a {orage|thunderstorm} means heading in.",
                  "Near the coast in summer, the {brise-de-mer|sea breeze} blows toward land in the afternoon; the {brise-de-terre|land breeze} blows toward the sea at night. {houle|Swell} is a long wave from far away; {clapot|chop} is a short, disordered sea."],
            "q": "The forecast says “wind force 6, gusts 8”. Convert force 6 to knots and say what force 8 means.",
            "a": "Force 6: 22 to 27 knots. Force 8: 34 to 40 knots, a gale — to be avoided by a beginner crew.",
        },
        "meteo-offshore": {
            "t": "Offshore weather",
            "p": ["Offshore, everything that protected you near the coast disappears: no coastal bulletin every three hours on VHF (the short-range ship's radio), no harbour to run to before the wind shifts. A passage lasts three to ten days or more, so the forecast stops being a service you listen to and becomes a resource you carry, like water or diesel. Picture it this way: before casting off you fill the boat with ten days of wind charts, and you already know when you will replace them with fresh ones. A forecast ages fast: the older it is, the more it lies. The sailor's question changes from \"what will tomorrow be like?\" to \"what am I sure of, and until when?\"",
                  "The GRIB file is the vehicle for that resource: a very compact binary file holding, for each point of a grid laid over the chart, the forecast wind, pressure and sometimes waves, current or cloud, for every time step (every three or six hours). You choose an area, say twenty degrees by twenty, a resolution, the parameters and a horizon, meaning how far into the future you want the forecast to run. The size depends on those choices: wind and pressure over three days fit in a few dozen kilobytes, wind, waves and current over ten days in a few hundred. That size decides whether the file can cross a slow satellite link. Each model refreshes in cycles called runs, four times a day for the main ones: download the latest and always note its issue time, because a GRIB without a time is worthless.",
                  "A GRIB is only the output of a model, and there are several global models. Each cuts the atmosphere into a grid of squares, its mesh: the smaller the squares, the finer the detail. The American GFS (NOAA) has a mesh of about 25 kilometres and runs out to sixteen days, but only the first seven to ten are reliable. The IFS of the European centre ECMWF has a mesh of about nine kilometres and a reputation for holding up better over ten days. The German ICON (DWD) has a mesh of thirteen kilometres and stops at about seven and a half days. All three have known tendencies: a coarse mesh smooths gusts and underestimates strong wind in a narrow channel, for example off a cape. Above all, when two models disagree, it is not a problem: it is information. Like two friends giving different routes to the same harbour, their disagreement tells you the atmosphere is unstable that day, so keep a margin.",
                  "Ensembles push the idea further: the model is run twenty to fifty times with tiny changes at the start, and each run is called a member. If the members stay bunched, the forecast is reliable; if they fan out, it is not. That spread measures confidence, and you read it on an ensemble meteogram: one curve per member, the bundle widening with time. Beware of averaging: if half the members take the low north of your route and half south of it, the average announces a moderate wind that nobody will actually feel. It is the route that goes round an island by crossing the middle, over the rocks. Even the median scenario can lie. So read the whole fan, find the worst plausible scenario and decide whether boat and crew can take it.",
                  "On the pressure chart, learn to recognise what arrives in thirty-six hours. A depression is a centre of low pressure, spotted by tightly packed isobars (lines of equal pressure, in hectopascals): the closer they are, the stronger the wind. A warm front comes first: the barometer falls, high cirrus thickens, rain sets in, and the wind veers to the right in the northern hemisphere. The cold front follows: a line of squalls, a sudden shift and stronger wind, then clear sky and rising pressure. In the tropics the picture changes: the trade winds are steady north-easterlies (north of the equator) or south-easterlies (south of it), fifteen to twenty-five knots, followed for days. They meet in the intertropical convergence zone, the doldrums, a band of calms and violent squalls around 5° north, crossed where it is narrowest.",
                  "Receiving weather without a network is an art of its own. On HF (shortwave, range of thousands of miles) you pick up weatherfax for free, charts broadcast as images by stations such as Northwood or Pinneberg: you need a receiver, a decoder and patience, and the charts are analyses, not files you can zoom. By Iridium satellite, a phone or box sends and receives compressed mail: you ask an automatic server for a GRIB by email and it replies within minutes, for a few euros per megabyte and at 1990s modem speed. HF email is very slow but works everywhere. NAVTEX is a receiver that prints safety notices and bulletins on a fixed frequency, but its range barely exceeds two to three hundred miles: offshore it falls silent, and another satellite service, SafetyNET, broadcasts the warnings. What does not work: counting on 4G beyond a few miles, or on a single channel. Carry two sources, test them before leaving, and keep a log of what they predicted."],
            "q": "Yesterday's GRIB forecast 25 knots of south-westerly in 48 hours. This morning a second model says 40 knots at the same time. What do you do?",
            "a": "You neither pick one at random nor average them. The disagreement is information: the atmosphere is unstable. Check the issue time of both files, look at the ensemble to estimate the spread, then prepare the boat for the harder scenario (40 knots): sails reefed early, route away from the area, a fallback plan.",
        },
        "meteo-lac": {
            "t": "Lake weather",
            "p": [
                "A lake has no tide and no swell from the open sea: the waves you see are the ones the wind builds on the spot, and they drop almost as soon as it does. The stretch of water is narrow, often four or five kilometres across, and mountains of a thousand metres rise two kilometres from the shore. That terrain is a second engine: it heats, it cools, and it funnels the wind or blocks it. Picture a bathtub ringed by walls: the water stays flat or slops about suddenly, depending on what the walls do. That is why yesterday's forecast says almost nothing about the afternoon. It gives the regional average wind, that is, the kind of day ahead: a steady wind, a breeze, or storms. The exact hour and the exact place you read on site, at the water's edge.",
                "The breeze is the lake's engine. A thermal breeze is a wind born of a temperature difference. In the morning, water and land are about the same temperature and the lake is flat. Then the sun heats the slopes and the valley far faster than the water: warm air rises there, and cooler air from the lake moves in to replace it. That is the valley wind, flowing up towards the hills. It starts around eleven or noon, peaks between three and four in the afternoon, often at eight to fifteen knots, and drops as the sun sinks. In the evening the flow sometimes reverses: air cooled on the slopes slides back down to the water; on Lake Geneva the one that pours off the Jura is called the joran. Tell it apart from a gradient wind, the one drawn by the large-scale pressure map, like the bise, the north-easterly that blows over the whole lake for hours, day and night. A gradient wind has a duration, a breeze has a timetable: when the first is strong, it flattens the second.",
                "Shores twist the wind. Under a headland the air has to go round the point and it squeezes together, like water in a pinched garden hose: over a few hundred metres the wind sometimes gains a whole Beaufort force. Behind a high shore (cliff, forest, town) it is the opposite: the wind shadow is the zone downwind of an obstacle where the wind is weaker and disordered. It reaches ten to fifteen times the obstacle's height, and a hundred-metre hillside can leave over a kilometre of dead water off its shore. Finally the gust down a gully: cold air from the slopes flows like water along a ravine bed and bursts onto the lake. You see it coming as a dark patch on the water, then it arrives with twenty degrees of shift and ten more knots. Before approaching a shore, look on the chart for headlands, gullies and valleys running at right angles to the shore.",
                "The late-afternoon thunderstorm is born of heat and humidity built up over the day. Warm air climbs very high and forms a cumulonimbus, a huge cloud that can exceed ten kilometres in height. On a mountain lake it often arrives between four and seven in the evening, after a heavy day. Three signs show about forty minutes ahead. One: a cumulus that grows upward like a tower, its base turning dark and its top flattening into an anvil. Two: the wind drops, the air turns heavy, then a cold, brutal wind arrives from the cloud, sometimes against the breeze, before the rain. Three: distant rumbling or lightning; count the seconds between flash and thunder, three seconds make a kilometre. At the first sign, no debate: head for port, reduce sail, put lifejackets on. Crew sit low in the boat, away from the mast and shrouds. Do not try to dash across in front of the cloud, and do not sit downwind of a cliff.",
                "The forecast that really helps combines a model and your eyes. AROME is Météo-France's model with a 1.3-kilometre mesh: it cuts the country into squares 1.3 kilometres wide and recomputes several times a day. It sees the big terrain, the valleys, the principle of the breeze and the moment a storm forms. It does not see a three-hundred-metre headland, a gully, or the wind shadow of a line of trees. No model resolves the wind at five hundred metres: at that scale, the local detail decides. So you add stations, anemometers at the water's edge that give the measured wind every ten minutes. You look at harbour webcams, which show the state of the water. You phone the club or the harbour office, and you ask the local sailors, who have sailed here for twenty years: they know what no chart says. Always cross at least three sources before loading the boat.",
                "Deciding means choosing among three answers. Go out: forecast, stations and sky tell the same story, and no storm is announced. Shorten: a doubt remains, for example a cumulus swelling over the ridge before noon; stay near the harbour, sail short tacks, and fix your return time before leaving, not when you are tired. Come in: the first sign of a storm, or a steady wind above the limit you set yourself. That leaves the hour of the look. Until launching, you watch the screen: it lags by twenty to thirty minutes, but it prepares the day. Once afloat, above all after three o'clock, the sky decides, not the phone: the sky is live. Look up every ten minutes, as you look at the compass.",
            ],
            "q": "It is 4:10 pm on a mountain lake. The forecast said a ten-knot thermal breeze and a low storm risk. The wind suddenly drops, the air turns heavy, and a cumulus over the ridge has risen into a dark tower. What do you do, and why right now?",
            "a": "Head in immediately. A dropping wind, heavy air and a cumulus climbing into a tower are the signs that come about forty minutes before a storm: this is the moment to act, not to wait for thunder. Reduce sail, put lifejackets on, seat the crew low and away from the mast, and make for the harbour. The forecast said low risk, but it gives a regional average: the sky is live.",
        },
        "meteo-cotier": {
            "t": "Coastal weather",
            "p": ["The coastal forecast is the text the weather service publishes for the strip of sea up to 20 miles off the coast. You read it online, you hear it on the VHF (the boat's radio), and NAVTEX, a receiver that prints maritime notices, picks it up without any phone line. For the next 24 hours it gives the mean wind in Beaufort force, the sea state, the visibility and the trend. What it says: an average over a zone covering dozens of miles of coast. What it leaves out: the wind in your bay, the exact hour of a squall, the sea over a tidal bar. It is like a country's average temperature: it does not tell you if it is cold at your door. So you cross-check: this morning's forecast against yesterday's, the sky you can see, a second source, and the VHF during the trip, which broadcasts gale warnings as they are issued. A forecast of force 5 can hide force 7 at the bottom of a narrow gut.",
                  "The tidal stream is the river of water the tide pushes along the coast. When it runs the same way as the wind, the sea lengthens and flattens. When it runs against the wind, it holds back the foot of each wave, which stands up: the sea becomes short and steep, and the chop, a short, disorderly sea, can break a boat that drives into it too fast. Picture a treadmill moving toward you: the faster it goes, the more jerky your steps. A pass, a narrow channel between two islands or two banks, and a bar, a shallow ridge of sand or rock in front of a harbour entrance, are the worst places: the water is squeezed there, and the swell rises and breaks, above all on the ebb, when the stream flows out against the incoming swell. You cross at slack water, the moment the stream stops, or with a fair stream, and never against wind and swell together.",
                  "The coast makes its own wind. The sea breeze comes from a difference in heat: in the afternoon the land warms, the hot air rises, and cool air from the sea moves in to replace it, sometimes at 10 or 15 knots. It starts around noon and dies in the evening. At night the land cools faster than the water and the movement reverses: that is the land breeze, weaker. Behind a cliff or high shore, the wind shadow, the zone where the relief cuts the wind, leaves a deceptive calm and eddies over several times the height of the obstacle. Between two headlands, or in a gut, the wind is squeezed like water in a pinched garden hose, and often gains a force. At the tip of a cape it bends round the land, accelerating in gusts, then drops on the other side. You can see these zones by the colour of the water: darker where the wind blows.",
                  "Fog forms when warm, humid air passes over colder water: its water vapour condenses into droplets, like mist on a cold window. In spring and early summer it is advection fog, which arrives with the wind and can last for days. On a clear, calm night it is radiation fog, born over cooled land, in an estuary or a harbour, and it lifts with the sun. The signs: light wind, very humid air, air temperature almost equal to the water's, a forecast that mentions mist or reduced visibility. On board you act before you can no longer see. You switch on the navigation lights, put on lifejackets, slow down, post a lookout on the bow who does not chat with the crew, and sound the fog signal of a sailing vessel under way: one long blast followed by two short ones, every two minutes. You note your GPS position, leave the channels where ships pass, and if visibility falls to a few boat lengths, you anchor out of the way.",
                  "A wave is described by three numbers. The height: crest to trough. The period: the seconds between two crests. The direction: where it comes from. The period changes everything. A wave of one and a half metres with a 12-second period is a long swell: the boat rises and falls gently. The same height with a 5-second period is a short chop, which hits the hull every five seconds, shakes the crew and makes the boat slam. At equal height, a long swell also carries far more energy: over shallow water it rises and breaks with much greater force. A beam sea makes the boat roll, and a breaking crest can knock it down: you change course to take it at 45 degrees. A following sea pushes the boat, which surfs: the helm stiffens, the boat can broach, or gybe without warning. You reduce sail, hold the helm firmly and keep your speed under control.",
                  "An approaching low announces itself through pressure. The barometer measures air pressure in hectopascals, hPa. A slow fall, one hPa an hour, warns of a rising wind; six hPa in three hours, of a gale close by. The order of signs is almost always the same. First a long swell from far away, before any wind. Then thin white clouds high in the sky, cirrus, then a veiled sky with a halo round the sun. Then the sky thickens and lowers, the barometer plunges, rain arrives, and the wind veers. Between two disturbances, the weather window is the calm spell that lets you get home or round a cape. You measure it in advance, with the forecast. The port of refuge is chosen before you leave, in clear weather, not in the rain: you note it, you know its entrance, at what state of tide it can be taken, and from which wind it is sheltered. When the long swell arrives and the barometer falls, there is no debate: you go.",
                  ],
            "q": "You are sailing in a bay. The forecast gives a westerly of force 4. In three hours the pressure goes from 1,018 to 1,012 hPa, and a long swell arrives from the south-west. Your port of refuge is entered through a pass facing west, and the tide is ebbing. What do you do, and why?",
            "a": "Six hPa in three hours: a gale is close, and the long swell that comes before the wind confirms it. You head in at once, before the wind has built the sea. The pass faces west and the ebb flows out against the swell: the worst moment, a steep, breaking sea. So you time your arrival for slack water or the start of the flood; if you cannot, you choose another refuge, sheltered from the west, decided in advance.",
        },
        "meteo-regate": {
            "t": "Race weather",
            "p": ["The wind on the water is not the wind in the model. A model is a computer calculation on a grid several kilometres wide: it gives an average, not the wind under your bow. On the water you read the racing area. Three sources agree. The masthead fly, a small ribbon at the top of the mast, shows where the wind comes from right now. A puff is a patch of stronger wind: it shows as a dark patch on the water, where the surface is rougher, while smooth, pale water means light wind. And the other boats: a sail that suddenly heels, a rival speeding up in the distance, is free information. Before the first signal, sail a few trial tacks and write down your compass heading close-hauled on each. That is your measurement of the day, far more reliable than any website.",
                  "The wind never blows like a ruler: it turns. An oscillation is a regular back-and-forth around a mean direction, say ten degrees right then ten degrees left, every five to ten minutes. A persistent shift is a lasting change: the wind turns and does not come back. They are not the same, and you do not play them the same way. For an oscillation, tack when the wind lets you down: you are headed on one tack, and the other tack becomes better. For a persistent shift, go to the side the wind is turning from, because it arrives there first. The favoured side is the one that gets closer to the windward mark. Picture a staircase: each time you take the right tack, you climb one more step above the others. Choosing a side wins those steps, and loses them if you are wrong.",
                  "Land, trees and buildings bend the wind. Wind shadow is the area downwind of an obstacle, where the wind is weak and disordered, over a distance up to ten times the obstacle's height. A cliff, a row of poplars, a shed or a ship's hull: avoid passing behind them. Conversely, wind speeds up when it is channelled: between two islands, along a valley, at the end of a breakwater, like water in a pinched hose. A shore effect is a change of wind near the coast, caused by the land heating and by friction, which slows the air at the surface. The wind often turns about twenty degrees there. Finally, the header near the shore is the wind that gives way when you get too close: you are trapped and watch the others go by. Study the terrain on the chart the night before, then confirm it on the water during the warm-up.",
                  "The forecast the evening before prepares the day. Choose a trusted source, often the official weather service bulletin, and a fine-mesh model, which cuts the region into squares of a few kilometres, rather than the world model. Read it three times: the evening before around eight, in the morning on waking, and once more an hour before launching. If the three readings agree, the forecast is reliable; if they contradict, keep both scenarios. At the morning briefing keep only five things: wind direction, mean strength and gusts, the time it should change, the tide, and the time a squall or thunderstorm may arrive. The rest is noise. Write these five lines in your notebook, the same way each day, so you can compare with reality afterwards.",
                  "The sky is a free measuring instrument. A cumulus is the white cloud with sharp edges, shaped like a cauliflower: it forms where warm air rises, and the wind coming down beneath it is often stronger than the wind of the day before. Under a cumulus you find a puff, which you see coming as the dark patch on the water. Cumulus lined up in streets, like roads, signal a well-established wind along their direction. A roll cloud is a long cylinder-shaped cloud under a squall front: it is the sign a gust is arriving. A squall, the dark cloud trailing a curtain of rain, brings stronger wind, with a sudden shift in the minutes before the rain. A cloud that swells upward before your eyes announces a thunderstorm: no discussion, you go in. Look at the sky every ten minutes, as you look at the compass.",
                  "On race day, decide with a grid written before the start. No decisions made in the heat of the moment, when you are tired and the start is near. The grid fits in four lines. Plan A: the side of the course you want to play, with the reason. Plan B: what you do if plan A is wrong. The signal that changes your mind: a precise, measurable fact, for example \"if the wind turns more than fifteen degrees left for ten minutes, we switch to plan B\". And the safety limit: the wind strength beyond which you go ashore. After the race, fill in the weather log: what was forecast, what happened, the plan you played, and what you would do differently. A race without a log teaches nothing; with twenty logs, you know your racing area better than any model."],
            "q": "You are on the start line. The wind oscillates ten degrees around 230°, every seven minutes. It has just moved to 240°, and the morning's mean wind was 230°. What is the first thing you do, and when do you decide to change plan?",
            "a": "Compare with the mean: 240° is ten degrees to the right, so the end of an oscillation, not a shift. You do not abandon plan A for that. The signal that changes your mind is fixed in advance: if the wind stays at 240° for more than ten minutes without coming back toward 230°, it is no longer an oscillation but a persistent shift, and you switch to plan B by going to the side the wind is turning from.",
        },
        "balisage": {
            "t": "Buoyage and lights",
            "p": ["Buoyage guides and warns of dangers. In Europe we follow the IALA system, region A. Lateral marks line a channel; they are described in the conventional direction, when entering a harbour from seaward.",
                  "Port-hand mark: red, cylindrical (left on your port side). Starboard-hand mark: green, conical (left on your starboard side). Entering, you see red to the left and green to the right; leaving, it is the opposite.",
                  "A cardinal mark is named after the side where the safe water lies: a North cardinal is passed to the north of it. North: black above, yellow below; South: yellow above, black below; East: black-yellow-black; West: yellow-black-yellow.",
                  "A black {bouee|buoy} with red bands marks an isolated danger (stay well clear); a buoy with red and white vertical stripes, safe water; a yellow mark, a special area.",
                  "At night, a sailing boat under sail shows a red light to port, a green light to starboard and a white light at the stern; if she is under 20 metres, she may combine them in a single tricolour lantern at the masthead. As soon as she is driven by her engine, even with sails up, she shows the lights of a power-driven vessel: tricolour off, she shows sidelights, a sternlight and a “masthead light”, a white light shining forward (225° arc) which is not necessarily at the very top of the mast. Under 12 metres, an all-round white light may replace the masthead light and the sternlight; the sidelights stay on."],
            "q": "You are entering harbour from seaward and see a red cylindrical buoy. Which side do you leave it?",
            "a": "To port (red to the left when entering).",
        },
        "abordage": {
            "t": "Avoiding collisions at sea (COLREG)",
            "p": ["COLREG is the 1972 international regulation for preventing collisions at sea (RIPAM in French). It applies to all vessels, sailboats included; during a race, the racing rules govern competitors among themselves (chapters 9 to 11).",
                  "Three duties come before any right-of-way rule: keep a look-out (rule 5), recognise risk of collision — if the bearing of an approaching vessel does not change, risk exists (rule 7) — and act early and clearly (rule 8).",
                  "Remember two roles: the vessel that must keep out of the way acts early and clearly; the other keeps course and speed as long as the first acts.",
                  "In short, under sail: wind on different sides, the one with wind on the port side gives way; same side, the windward boat gives way; the overtaking boat gives way; a power boat gives way to a sailboat."],
            "q": "Two sailboats cross at sea, outside a race. The first has the wind on starboard, the second on port. Which gives way, and under which rule?",
            "a": "The one with the wind on port gives way (COLREG 12 a) i)).",
        },
        "depart": {
            "t": "Racing: the start and the course",
            "p": ["A race is run by the {comite-de-course|race committee}, which sets, from its {bateau-comite|committee boat}, the {ligne-de-depart|starting line}: the space between the committee boat and a {marque-de-depart|starting mark} (a buoy). Before the {signal-de-depart|starting signal}, you stay on the pre-start side of the line.",
                  "If any part of a boat's hull is on the course side of the line at the signal, it is an {faux-depart|early start}: she must return and start again. If the committee cannot identify the boats, it may signal a {rappel-general|general recall}. Beware: under the U flag or the black flag (RRS 30.3 and 30.4) there is no individual recall; a boat identified with any part of her hull, during the last minute, in the triangle formed by the ends of the line and the first mark is disqualified without a hearing, and going back changes nothing. If the race is restarted, that disqualification is dropped under the U flag, but not under the black flag.",
                  "The {parcours|course}, described in the sailing instructions, generally goes: start, beat to the {bouee-au-vent|windward mark}, run to the {bouee-sous-le-vent|leeward mark} or a {porte|gate}, sometimes several laps, then {arrivee|finish} on the {ligne-d-arrivee|finishing line}."],
            "q": "At your start, the committee displays flag X with one sound. What does it mean for you, and what do you do?",
            "a": "It is an individual recall (RRS 29): at least one boat must go back, not necessarily yours. It concerns you if, at the signal, part of your hull was on the course side, or if you still have to comply with rule 30.1 (I flag). In that case you sail back until your hull is completely on the pre-start side (across an extension of the line if rule 30.1 applies), then cross the line; until you have, you have not started.",
        },
        "priorites": {
            "t": "Racing: right of way",
            "p": ["In a race, Part 2 of the {regles-de-course|racing rules} says who keeps clear of whom. Two notions are enough to read it: the tack (chapter 2) and overlap. A boat is “clear astern” of another when her hull is entirely behind a line abeam of the other's aftermost point; otherwise the boats are overlapped.",
                  "Read the rules in order: opposite tacks (10); same tack, overlapped (11) or not overlapped (12). A boat that is tacking (13) comes first. Rules 14 to 17 limit the rights that rules 10 to 13 give.",
                  "A boat with {priorite|right of way} may hold her course, but must not change it without giving the other room to keep clear. If you think a rule was broken, you can report it: that is a {protestation|protest}."],
            "q": "A is on starboard tack, B on port tack; their courses converge. B sees A is not altering course. Who keeps clear, under which rule? What must A do if she sees B is not keeping clear?",
            "a": "B keeps clear (RRS 10). A, though she has right of way, must avoid contact as soon as it is clear B is not keeping clear (RRS 14).",
        },
        "marques": {
            "t": "Racing: marks, obstructions and penalties",
            "p": ["At marks, things tighten. The zone is the circle of three hull lengths around the mark. When two boats must leave the mark on the same side and one is in the zone, rule 18 applies.",
                  "Mark-room is room to sail to the mark, then to round it on the required side. Obstructions (a rock, an anchored boat…) have their own rules (19 and 20).",
                  "A boat that thinks she broke a rule can exonerate herself on the water, without waiting: she takes a two-turns {penalite|penalty} ({tour-de-penalite|turns}; only one for rule 31). Otherwise the other boat may protest and a {jury|jury} decides after the race.",
                  "Whatever the rule, sportsmanship comes first: you do not win by cheating."],
            "q": "Two overlapped boats reach a mark to be left to port; A is inside, B outside, and one is in the zone. Who must give mark-room?",
            "a": "B, the outside boat, gives A, the inside boat, mark-room (RRS 18).",
        },
        "securite": {
            "t": "Safety at sea",
            "p": ["Before leaving: read the {bulletin-meteo|weather forecast}, check the equipment, tell someone your expected return time. On board, everyone has a suitable lifejacket, worn whenever conditions require.",
                  "Three levels of VHF call, on channel 16 (distress watch): MAYDAY (said three times) for grave and imminent danger; PAN PAN for urgency without immediate danger; SÉCURITÉ for a navigational or weather warning.",
                  "In France, sea rescue is coordinated by the CROSS, reachable on channel 16 or, from a mobile phone, on 196.",
                  "{homme-a-la-mer|Man overboard}: shout “man overboard”, throw a lifebuoy, point someone who never loses sight of the person, then raise the alarm. There are several recovery methods: learn one in practice, with an instructor."],
            "q": "When do you use MAYDAY, and when PAN PAN?",
            "a": "MAYDAY: grave and imminent danger to a person or the boat. PAN PAN: urgency without immediate danger, for example a breakdown you have under control.",
        },
    },
    "revision": [
        ("You head 270° (due west) with a north wind. Which point of sail, which tack?", "North is on your right: the wind comes over the starboard side, at right angles — a beam reach, starboard tack."),
        ("The tidal range is 8 m. How much does the water rise during the third hour of the flood?", "3/12 of 8 m = 2 m."),
        ("Two sailboats are on the same tack; A is to windward of B. Who gives way, at sea outside a race and then in a race?", "A, in both cases: COLREG 12 a) ii) at sea, RRS 11 in a race (overlapped boats)."),
        ("Which lateral mark do you leave to starboard when entering harbour? And what do you say on VHF for grave and imminent danger?", "The green, conical one. “MAYDAY”, three times, on channel 16."),
    ],
}

TEXTES["it"] = {
    "titre": "Corso teorico di vela",
    "desc": "Un corso teorico di vela gratuito in {n} capitoli: vocabolario, andature, rotta, maree, meteo, segnalamento, COLREG e regole di regata (RRS 2025-2028), con esercizi corretti.",
    "h1": "Corso teorico di vela",
    "intro": "Un corso completo e gratuito, dal vocabolario della barca alle nozioni di base della patente costiera, in {n} capitoli. Ogni capitolo suppone solo i precedenti: leggili in ordine. Ogni regola è citata con il suo numero e titolo esatti, con ciò che impone; ogni capitolo termina con un esercizio corretto, il corso con quattro domande di ripasso. Nessuna iscrizione richiesta.",
    "sommaire": "Indice — {n} capitoli", "chap": "Capitolo", "regles": "Regole citate", "exo": "Esercizio", "corr": "Soluzione",
    "haut": "↑ Indice", "rev": "Ripasso del corso", "rev_intro": "Quattro domande che riprendono tutto il corso.", "schema": "Schemi",
    "note": "Fonti: Racing Rules of Sailing 2025-2028 (World Sailing, {lien}); COLREG 1972 (IMO), con i titoli del testo inglese ufficiale; segnalamento IALA, regione A. Questi riassunti non sostituiscono i testi, che fanno fede; i casi particolari non sono trattati e il corso non sostituisce né una formazione pratica né l'esame.",
    "regles_texte": {
        "rrs:10": "Quando due barche sono con mure opposte, la barca con mure a sinistra lascia strada alla barca con mure a dritta.",
        "rrs:11": "Quando due barche sono con la stessa mura e in ingaggio, la barca sopravento lascia strada a quella sottovento.",
        "rrs:12": "Quando due barche sono con la stessa mura e non in ingaggio, la barca che è a poppavia lascia strada a quella che è a prua.",
        "rrs:13": "Dopo aver superato la prua al vento, una barca lascia strada alle altre finché non è di bolina; in quel frattempo le regole 10, 11 e 12 non si applicano a lei.",
        "rrs:14": "Una barca evita il contatto con un'altra se ragionevolmente possibile; anche con diritto di rotta, deve agire appena è chiaro che l'altra non lascia strada.",
        "rrs:15": "Quando una barca acquisisce il diritto di rotta, deve prima lasciare all'altra lo spazio per allontanarsi, salvo che lo acquisisca per azione dell'altra.",
        "rrs:16": "Quando una barca con diritto di rotta cambia rotta, lascia all'altra lo spazio per allontanarsi.",
        "rrs:17": "Se una barca che era a poppavia diventa in ingaggio a meno di due lunghezze di scafo sottovento a una barca sulla stessa mura, non deve navigare più alta della sua rotta propria, salvo passare subito a poppa dell'altra.",
        "rrs:18": "Quando delle barche devono lasciare una boa dallo stesso lato e una è nella zona (tre lunghezze di scafo), la barca esterna, se sono in ingaggio, dà spazio alla boa a quella interna.",
        "rrs:19": "Quando barche in ingaggio passano un ostacolo, la barca esterna dà a quella interna lo spazio di passare tra sé e l'ostacolo.",
        "rrs:20": "Una barca che si avvicina a un ostacolo può chiamare per avere lo spazio di virare; la barca chiamata vira subito o risponde «Vira», poi lascia quello spazio.",
        "rrs:44": "Una barca che può aver infranto una regola della parte 2 o la regola 31 può esonerarsi eseguendo subito una penalità di due giri (ogni giro comprende una virata e un'abbattuta) dopo essersi allontanata dalle altre; in caso di danno grave o vantaggio significativo la penalità è il ritiro; per la regola 31 basta un giro.",
        "rrs:2": "Le barche e i loro armatori gareggiano secondo i principi riconosciuti di sportività e correttezza; una barca è penalizzata in base a questa regola solo se è chiaramente stabilito che li ha violati.",
        "rrs:1": "Una barca o un concorrente dà ogni aiuto possibile a ogni persona o nave in pericolo.",
        "rrs:26": "La partenza segue una sequenza di segnali: avviso cinque minuti prima del segnale di partenza (salvo diverso intervallo fissato dal bando o dalle istruzioni di regata), preparatorio quattro minuti prima, bandiera preparatoria ammainata un minuto prima, partenza a zero; fanno fede i segnali visivi, non il suono.",
        "rrs:29": "Se al suo segnale di partenza una parte dello scafo di una barca è sul lato percorso della linea, o se una barca deve rispettare la regola 30.1, il comitato espone la bandiera X con un segnale acustico (richiamo individuale), salvo quando si applica la regola 30.3 o 30.4. Se non può identificare le barche in difetto o c'è stato un errore nella procedura, può segnalare un richiamo generale (Primo Sostituto con due segnali acustici).",
        "rrs:30": "Quando è stata esposta la bandiera I, una barca con una parte dello scafo sul lato percorso della linea di partenza o di un suo prolungamento nell'ultimo minuto prima del suo segnale di partenza deve, prima di partire, passare da un prolungamento della linea finché tutto lo scafo è sul lato pre-partenza (regola 30.1).",
        "rrs:28": "Una barca parte, segue il percorso descritto nelle istruzioni di regata e arriva.",
        "rrs:31": "In regata, una barca non tocca una boa di partenza prima di partire, una boa che inizia, delimita o termina il lato che sta percorrendo, né una boa d'arrivo dopo aver tagliato il traguardo.",
        "col:5": "Ogni nave mantiene in ogni momento una vigilanza appropriata, visiva e auditiva, con tutti i mezzi disponibili.",
        "col:7": "Una nave usa tutti i mezzi disponibili per stabilire se c'è rischio di collisione; nel dubbio il rischio si ritiene esistente, in particolare se il rilevamento di una nave che si avvicina non cambia sensibilmente.",
        "col:8": "Una manovra per evitare la collisione è decisa, fatta con ampio anticipo e abbastanza ampia da essere vista dall'altra nave; si evita una serie di piccoli cambiamenti.",
        "col:12": "Due barche a vela: se ciascuna riceve il vento da lati diversi, quella che lo riceve da sinistra si tiene fuori rotta dall'altra; se lo ricevono dallo stesso lato, quella sopravento si tiene fuori rotta da quella sottovento.",
        "col:13": "Ogni nave che ne raggiunge un'altra si tiene fuori rotta da quella che sta raggiungendo; raggiunge chi arriva da più di 22,5° a poppavia del traverso dell'altra.",
        "col:14": "Due navi a propulsione meccanica che si presentano prua contro prua cambiano ciascuna rotta a dritta e si incrociano sinistra contro sinistra.",
        "col:15": "Due navi a propulsione meccanica con rotte che si incrociano: quella che vede l'altra a dritta si tiene fuori rotta e, se possibile, evita di passarle davanti.",
        "col:16": "La nave che deve tenersi fuori rotta agisce il più presto possibile e in modo deciso per passare ben al largo.",
        "col:17": "La nave che non deve tenersi fuori rotta mantiene rotta e velocità; può manovrare appena è evidente che l'altra non si scosta, e deve farlo se la collisione non può più essere evitata dalla sola manovra dell'altra.",
        "col:18": "Una nave a propulsione meccanica in navigazione si tiene fuori rotta da una nave a vela (e da una nave non governata, con capacità di manovra limitata o che pesca).",
        "col:25": "Una nave a vela in navigazione mostra fanali di via (rosso a sinistra, verde a dritta) e un fanale di poppa bianco.",
    },
    "ch": {
        "vocabulaire": {
            "t": "La barca e il suo vocabolario",
            "p": ["Una barca a vela si descrive con le sue parti. Lo {coque|scafo} è il corpo della barca; la {etrave|prua} è la parte anteriore, la {etambot|poppa} quella posteriore. Il {pont|ponte} lo copre, e il {cockpit|pozzetto} è dove ci si siede a timonare.",
                  "Guardando verso prua, la {babord|sinistra} (babordo) è a sinistra (luce rossa, di notte) e la {tribord|dritta} (tribordo) a destra (luce verde).",
                  "L'{mat|albero} porta le vele: la {grand-voile|randa}, fissata all'albero e al {bome|boma}, e a prua il {foc|fiocco} o il {genois|genoa}. Si alzano con le {drisse|drizze} e si regolano con le {ecoute|scotte}. A bordo una corda si chiama {bout|cima}.",
                  "Sott'acqua la {quille|deriva} limita lo scarroccio e il suo {lest|zavorra} raddrizza la barca; il {safran|timone}, comandato dalla {barre|barra}, la dirige."],
            "q": "Siete al timone e guardate verso prua. Da che parte è la dritta, e che colore di luce vi è di notte?",
            "a": "A destra; la luce di dritta è verde (la sinistra porta la luce rossa).",
        },
        "vent": {
            "t": "Il vento e le andature",
            "p": ["Il vento prende il nome da dove viene: un vento del nord soffia verso sud. Il lato da cui viene è {au-vent|sopravento}; il lato opposto è {sous-le-vent|sottovento}.",
                  "Una barca a vela non può avanzare contro vento: ai due lati di quella direzione, per circa 45 gradi, c'è la {zone-de-non-vent|zona di non-vento}. Avanza in tutte le altre direzioni, dette {allure|andature}.",
                  "Dalla più vicina al vento alla più lontana: la {pres|bolina} (circa 45° dal vento), il {bon-plein|bolina larga}, il {travers|traverso} (90°), il {largue|lasco} (circa 120°–135°) e la {vent-arriere|poppa} (180°).",
                  "La mura dice da che lato arriva il vento: {tribord-amures|mure a dritta} se arriva dal lato destro, {babord-amures|mure a sinistra} da quello sinistro.",
                  "A bordo si sente il {vent-apparent|vento apparente}, somma del {vent-reel|vento reale} e del vento creato dal moto della barca; sembra venire più da prua del vento reale."],
            "q": "Il vento arriva da destra, perpendicolare all'asse della barca. Quale andatura, quale mura?",
            "a": "Il traverso, mure a dritta (il vento arriva da dritta).",
        },
        "manoeuvres": {
            "t": "Regolare le vele e manovrare",
            "p": ["Le vele si regolano secondo l'andatura: si {border|cazza} (si tira la scotta) per andare verso il vento, si {choquer|lasca} (si molla) per allontanarsene. Una vela che {faseyer|sbatte} è lascata troppo.",
                  "Per cambiare direzione: {lofer|orzare} è avvicinarsi al vento; {abattre|poggiare} è allontanarsene.",
                  "{virer|Virare} è far passare la prua attraverso il vento; si avvisa l'equipaggio con «{pare-a-virer|pronti a virare}». {empanner|Abbattere} (strambare) è far passare la poppa nell'asse del vento: il boma attraversa la barca, ed è pericoloso; si annuncia «{pare-a-empanner|pronti a strambare}» e si bada alla consegna {attention-a-la-bome|attenzione al boma}.",
                  "Quando il vento rinforza, la barca {gite|sbanda} di più: si lascano le scotte, si orza piano, oppure si {prendre-un-ris|prende una mano di terzaroli}, cioè si riduce la superficie della randa."],
            "q": "Il vento rinforza e la barca sbanda troppo. Citate due gesti per alleggerirla.",
            "a": "Lascare le scotte (soprattutto della randa) e prendere una mano di terzaroli; si può anche orzare un poco perché le vele portino meno.",
        },
        "cap": {
            "t": "Rotta, distanza e carta",
            "p": ["La {cap|prua bussola} (rotta) è la direzione della barca, in gradi da 0 a 360 dal nord: 090° è est, 180° sud, 270° ovest.",
                  "Il {noeud-vitesse|nodo} è l'unità di velocità: un miglio nautico all'ora. Un miglio vale 1 852 metri, cioè un primo di latitudine, che si legge sulla scala verticale della carta. Distanza = velocità × tempo.",
                  "La bussola dà la rotta bussola. Corretta per la deviazione (propria della barca) dà la rotta magnetica; corretta per la declinazione (scarto tra nord magnetico e nord vero, indicata sulla carta) dà la prua vera, la direzione dell'asse della barca rispetto al nord vero. Per raggiungere un punto, si traccia sulla carta la rotta da seguire sul fondo; se ne ricava la prua vera da tenere, considerando la corrente e lo scarroccio. Una declinazione ovest è negativa: vera = magnetica + declinazione.",
                  "Il vento spinge la barca di lato e la scosta dalla direzione in cui punta: è lo {derive|scarroccio}; il percorso seguito rispetto all'acqua si chiama rotta di superficie. La corrente, invece, sposta la massa d'acqua, e la barca con essa. Combinando la rotta di superficie e la corrente, ciascuna con la sua direzione e la sua velocità, si ottiene la {route-fond|rotta sul fondo}, la rotta realmente seguita sul fondo, che può essere diversa dalla prua."],
            "q": "Navigate a 6 nodi. In quanto tempo percorrete 15 miglia?",
            "a": "15 ÷ 6 = 2,5 ore, cioè 2 h 30.",
        },
        "marees": {
            "t": "Maree e correnti",
            "p": ["La {maree|marea} è la salita e la discesa del mare, circa due volte al giorno. Il mare sale durante il {flot|flusso} fino all'{pleine-mer|alta marea}, poi scende durante il {jusant|riflusso} fino alla {basse-mer|bassa marea}. Passano circa sei ore tra alta e bassa marea.",
                  "L'{marnage|escursione di marea} è la differenza di altezza tra alta e bassa marea. Alla {etale|stanca}, al momento dell'inversione, non c'è quasi {courant|corrente} di marea.",
                  "La regola dei dodicesimi stima l'altezza durante la marea: dell'escursione, l'acqua sale di 1/12 la prima ora, 2/12 la seconda, 3/12 la terza, 3/12 la quarta, 2/12 la quinta, 1/12 la sesta.",
                  "La corrente di marea porta la barca: favorevole aiuta, contraria frena. Quando la corrente è contro vento, il mare diventa più corto e ripido."],
            "q": "L'escursione di marea è 6 m. Di quanto è salita l'acqua dopo due ore di flusso?",
            "a": "1/12 + 2/12 = 3/12, cioè 1/4 di 6 m: 1,5 m.",
        },
        "meteo": {
            "t": "Il meteo",
            "p": ["La scala {beaufort|Beaufort} classifica il vento da 0 a 12: forza 4 = 11–16 nodi, forza 6 = 22–27 nodi, forza 8 = 34–40 nodi (burrasca). Oltre la forza 6 la navigazione richiede esperienza.",
                  "Un {anticyclone|anticiclone} è una zona di alta pressione (sopra circa 1 013 hPa): tempo stabile, vento debole. Una {depression|depressione} è una zona di bassa pressione: nuvole, pioggia, vento più forte. Nell'emisfero nord il vento gira in senso orario attorno a un anticiclone, antiorario attorno a una depressione.",
                  "Prima di partire si legge il {bulletin-meteo|bollettino meteo}: vento medio, {rafale|raffiche}, stato del mare. Un {grain|groppo} è una raffica breve con pioggia; il {orage|temporale} impone di rientrare.",
                  "Vicino alla costa, d'estate, la {brise-de-mer|brezza di mare} soffia il pomeriggio verso terra; la {brise-de-terre|brezza di terra} soffia la notte verso il largo. L'{houle|onda lunga} (mare lungo) viene da lontano; il {clapot|moto ondoso corto} è un mare corto e disordinato."],
            "q": "Il bollettino annuncia «vento forza 6, raffiche a 8». Convertite la forza 6 in nodi e dite cosa significa la forza 8.",
            "a": "Forza 6: 22–27 nodi. Forza 8: 34–40 nodi, una burrasca — da evitare per un equipaggio principiante.",
        },
        "meteo-offshore": {
            "t": "Il meteo d'alto mare",
            "p": ["Al largo scompare tutto ciò che vi proteggeva vicino alla costa: niente bollettino costiero ogni tre ore in VHF (la radio di bordo a corto raggio), niente porto dove rifugiarsi prima che il vento giri. Una traversata dura da tre a dieci giorni o più, e la previsione smette di essere un servizio che si ascolta per diventare una risorsa che si porta con sé, come l'acqua o il gasolio. Prima di mollare gli ormeggi si riempie la barca di carte del vento per dieci giorni, sapendo già quando le si sostituirà con carte nuove. Una previsione invecchia in fretta: più è vecchia, più mente. La domanda del navigante cambia: non più «che tempo farà domani?», ma «di che cosa sono sicuro, e fino a quando?».",
                  "Il file GRIB è il veicolo di questa risorsa: un file binario compattissimo che contiene, per ogni punto di una griglia posata sulla carta, il valore previsto di vento, pressione e talvolta onde, corrente o nuvole, per ogni passo temporale (ogni tre o sei ore). Si scelgono un'area, per esempio venti gradi per venti, una risoluzione, i parametri e un orizzonte, cioè fino a quale ora futura arriva la previsione. Il peso dipende da queste scelte: vento e pressione su tre giorni stanno in poche decine di kilobyte, vento, onde e corrente su dieci giorni in qualche centinaio. È il peso che decide se il file passa su un collegamento satellitare lento. Ogni modello si aggiorna a cicli, detti «run», quattro volte al giorno: si scarica il più recente e si annota sempre l'ora di emissione, perché un GRIB senza ora non serve a nulla.",
                  "Un GRIB è solo l'uscita di un modello, e i modelli globali sono più d'uno. Ognuno divide l'atmosfera in una griglia di quadrati, la sua maglia: più i quadrati sono piccoli, più il dettaglio è fine. Il GFS americano (NOAA) ha una maglia di circa 25 chilometri e prevede fino a sedici giorni, ma solo i primi sette o dieci sono affidabili. L'IFS del centro europeo ECMWF ha una maglia di circa nove chilometri e fama di tenere meglio a dieci giorni. L'ICON tedesco (DWD) ha una maglia di tredici chilometri e si ferma verso i sette giorni e mezzo. Tutti hanno tendenze note: una maglia larga smussa le raffiche e sottostima il vento forte in un passaggio stretto, per esempio vicino a un capo. Soprattutto, quando due modelli divergono non è un problema: è un'informazione. Come due amici che indicano strade diverse per lo stesso porto, il loro disaccordo dice che quel giorno l'atmosfera è instabile, quindi bisogna tenere margine.",
                  "Gli ensemble spingono oltre l'idea: il modello viene lanciato da venti a cinquanta volte con minime variazioni iniziali, e ogni lancio si chiama membro. Se i membri restano uniti la previsione è affidabile; se si aprono a ventaglio, no. Questa dispersione misura la fiducia e si legge su un meteogramma d'ensemble: una curva per membro, con il fascio che si allarga col tempo. Attenzione alla media: se metà dei membri fa passare la depressione a nord della vostra rotta e l'altra metà a sud, la media annuncia un vento moderato che nessuno vivrà. È la rotta che aggira un'isola passando in mezzo, sugli scogli. Anche lo scenario mediano può mentire. Si legge dunque tutto il ventaglio, si individua il peggiore scenario plausibile e si decide se barca ed equipaggio lo reggono.",
                  "Sulla carta della pressione bisogna riconoscere ciò che arriva tra trentasei ore. Una depressione è un centro di bassa pressione, riconoscibile dalle isobare (linee di uguale pressione, in ettopascal) fitte: più sono vicine, più il vento è forte. Il fronte caldo viene per primo: il barometro scende, il cielo si vela di cirri poi si copre, arriva la pioggia, e nell'emisfero nord il vento gira verso destra. Il fronte freddo segue: una linea di groppi, un vento che gira di colpo e rinforza, poi cielo sereno e pressione in risalita. Ai tropici il quadro cambia: gli alisei sono venti regolari da nord-est (a nord dell'equatore) o da sud-est (a sud), da quindici a venticinque nodi, che si seguono per giorni. Si incontrano nella zona di convergenza intertropicale, il pentolone, una fascia di calme e groppi violenti attorno a 5° nord, da attraversare dove è più stretta.",
                  "Ricevere il meteo senza rete è un'arte a parte. In HF (onde corte, portata di migliaia di miglia) si capta gratis il weatherfax, carte trasmesse come immagini da stazioni come Northwood o Pinneberg: servono un ricevitore, un decodificatore e pazienza, e le carte sono analisi, non file da ingrandire. Via satellite Iridium un telefono o un apparato invia e riceve posta compressa: si chiede un GRIB per e-mail a un server automatico che risponde in pochi minuti, per qualche euro al megabyte e con la velocità di un modem degli anni Novanta. La posta in HF è lentissima ma funziona ovunque. Il NAVTEX è un ricevitore che stampa avvisi di sicurezza e bollettini su una frequenza fissa, ma la portata supera di poco duecento o trecento miglia: al largo tace, e a diffondere gli avvisi è un altro servizio satellitare, SafetyNET. Ciò che non funziona: contare sul 4G oltre poche miglia, o su un solo mezzo. Si portano due fonti, le si prova prima di partire e si tiene un giornale di ciò che hanno previsto."],
            "q": "Il GRIB di ieri prevedeva vento di libeccio a 25 nodi fra 48 ore. Stamattina un secondo modello dice 40 nodi alla stessa ora. Che cosa fate?",
            "a": "Non si sceglie uno dei due a caso e non si fa la media. Il disaccordo è un'informazione: l'atmosfera è instabile. Si controlla l'ora di emissione dei due file, si guarda l'ensemble per stimare la dispersione, poi si prepara la barca allo scenario più duro (40 nodi): vele ridotte in anticipo, rotta lontana dalla zona, piano di ripiego.",
        },
        "meteo-lac": {
            "t": "Il meteo del lago",
            "p": [
                "Un lago non ha né marea né onda lunga dal largo: le onde che si vedono sono quelle che il vento costruisce sul posto, e calano quasi appena cala lui. Lo specchio d'acqua è stretto, spesso quattro o cinque chilometri, e rilievi di mille metri lo bordano a due chilometri dalla riva. Il rilievo è un secondo motore: scalda, raffredda, incanala il vento o lo taglia. Immaginate una vasca da bagno circondata da muri: l'acqua resta piatta o si agita di colpo, secondo ciò che fanno i muri. Per questo la previsione del giorno prima dice quasi nulla del pomeriggio. Dà il vento medio di una regione, cioè il tipo di giornata: vento stabile, brezza o temporale. L'ora esatta e il punto preciso si leggono sul posto, in riva all'acqua.",
                "La brezza è il motore del lago. Una brezza termica è un vento nato da una differenza di temperatura. Al mattino acqua e terra hanno circa la stessa temperatura e il lago è piatto. Poi il sole scalda i pendii e la valle molto più in fretta dell'acqua: l'aria calda sale e l'aria più fresca del lago prende il suo posto. È il vento di valle, che risale verso i rilievi. Si alza verso le undici o mezzogiorno, culmina tra le quindici e le sedici, spesso tra otto e quindici nodi, poi cala quando il sole scende. La sera il moto a volte si inverte: l'aria raffreddata sui pendii ridiscende verso l'acqua; sul Lemano quella che scende dal Giura si chiama joran. Va distinta dal vento di gradiente, quello disegnato dalla carta della pressione su larga scala, come la bise, il vento di nord-est che soffia per ore su tutto il lago, giorno e notte. Il vento di gradiente ha una durata, la brezza ha un orario: quando il primo è forte, schiaccia la seconda.",
                "Le rive torcono il vento. Sotto un promontorio l'aria deve aggirare la punta e si stringe, come l'acqua in un tubo da giardino pizzicato: su qualche centinaio di metri il vento guadagna a volte una forza. Dietro una riva alta (falesia, bosco, città) è il contrario: l'ombra di vento è la zona, sottovento a un ostacolo, dove il vento è indebolito e disordinato. Si estende per dieci o quindici volte l'altezza dell'ostacolo, e una collina di cento metri può lasciare oltre un chilometro d'acqua morta davanti alla riva. Infine la raffica di forra: l'aria fredda dei pendii scorre come acqua nel letto di un canalone e sbocca di colpo sul lago. La si vede arrivare come una macchia scura sull'acqua, poi giunge con venti gradi di rotazione e dieci nodi in più. Prima di avvicinare una riva, si cercano sulla carta promontori, forre e valli perpendicolari alla riva.",
                "Il temporale di fine pomeriggio nasce dal caldo e dall'umidità accumulati durante la giornata. L'aria calda sale molto in alto e forma un cumulonembo, una nuvola enorme che può superare i dieci chilometri di altezza. Su un lago di montagna arriva spesso tra le sedici e le diciannove, dopo una giornata afosa. Tre segni si vedono circa quaranta minuti prima. Uno: un cumulo che cresce verso l'alto come una torre, con la base scura e la sommità che si appiattisce a incudine. Due: il vento cala, l'aria diventa pesante, poi dalla nuvola arriva un vento freddo e brutale, a volte contrario alla brezza, prima della pioggia. Tre: un brontolio lontano o dei lampi; si contano i secondi tra lampo e tuono, tre secondi valgono un chilometro. Al primo segno non si discute: rotta verso il porto, vele ridotte, giubbotti addosso. Equipaggio seduto in basso, lontano dall'albero e dalle sartie. Non si tenta di passare davanti alla nuvola al largo, e non ci si mette sottovento a una falesia.",
                "La previsione che serve davvero unisce un modello e gli occhi. AROME è il modello di Météo-France con maglia di 1,3 chilometri: divide il paese in quadrati di 1,3 chilometri di lato e si ricalcola più volte al giorno. Vede i grandi rilievi, le valli, il principio della brezza e il momento in cui nasce un temporale. Non vede un promontorio di trecento metri, una forra, l'ombra di vento di un filare di alberi. Nessun modello risolve il vento a cinquecento metri: a quella scala decide il locale. Si completa con le stazioni, anemometri in riva all'acqua che danno il vento misurato ogni dieci minuti. Si guardano le webcam dei porti, che mostrano lo stato dell'acqua. Si telefona al circolo o alla capitaneria, e si interrogano i velisti del posto, che navigano qui da vent'anni: sanno ciò che nessuna carta dice. Si incrociano sempre almeno tre fonti prima di caricare la barca.",
                "Decidere è scegliere tra tre risposte. Uscire: bollettino, stazioni e cielo raccontano la stessa storia e nessun temporale è annunciato. Accorciare: resta un dubbio, per esempio un cumulo che gonfia sulla cresta prima di mezzogiorno; si resta vicino al porto, si fanno bordi corti e si fissa l'ora del rientro prima di partire, non quando si è stanchi. Rientrare: il primo segno di temporale, o un vento stabile sopra il limite che ci si è dato. Resta l'ora dello sguardo. Fino al varo si guarda lo schermo: ha venti o trenta minuti di ritardo, ma prepara la giornata. Una volta in acqua, soprattutto dopo le quindici, decide il cielo, non il telefono: il cielo è in diretta. Si alza la testa ogni dieci minuti, come si guarda la bussola.",
            ],
            "q": "Sono le 16:10 su un lago di montagna. Il bollettino prevedeva una brezza termica di dieci nodi e un rischio di temporale basso. Il vento cala di colpo, l'aria diventa pesante e un cumulo sopra la cresta è salito come una torre scura. Che cosa fate, e perché subito?",
            "a": "Si rientra immediatamente. Il vento che cala, l'aria pesante e il cumulo che sale come una torre sono i segni che precedono il temporale di circa quaranta minuti: è il momento di agire, non di aspettare il tuono. Si riducono le vele, si indossano i giubbotti, si fa sedere l'equipaggio in basso e lontano dall'albero, e si fa rotta verso il porto. Il bollettino indicava un rischio basso, ma dà una media regionale: il cielo, invece, è in diretta.",
        },
        "meteo-cotier": {
            "t": "Il meteo costiero",
            "p": ["Il bollettino costiero è il testo che il servizio meteorologico pubblica per la fascia di mare fino a 20 miglia dalla costa. Lo si legge online, lo si ascolta in VHF (la radio di bordo) e il NAVTEX, un ricevitore che stampa gli avvisi marittimi, lo riceve senza linea telefonica. Per le prossime 24 ore dà il vento medio in forza Beaufort, il mare, la visibilità e la tendenza. Ciò che dice: una media su una zona di decine di miglia di costa. Ciò che tace: il vento nella vostra baia, l'ora esatta di un groppo, il mare su una secca di marea. È come la temperatura media di un paese: non dice se fa freddo alla vostra porta. Si incrocia quindi: il bollettino del mattino con quello della sera prima, il cielo che si vede, una seconda fonte, e la VHF durante l'uscita, che trasmette gli avvisi di burrasca appena emessi. Un bollettino a forza 5 può nascondere forza 7 in fondo a una strettoia.",
                  "La corrente di marea è il fiume d'acqua che la marea spinge lungo la costa. Quando va nello stesso senso del vento, il mare si allunga e si appiattisce. Quando va contro il vento, frena il piede di ogni onda, che si impenna: il mare diventa corto e ripido, e il moto ondoso corto e disordinato può spezzare una barca che lo affronta troppo veloce. Immaginate un tapis roulant che viene verso di voi: più va veloce, più i passi diventano a scatti. La bocca, un canale stretto tra due isole o due banchi, e la barra, un fondale basso di sabbia o roccia davanti all'ingresso di un porto, sono i punti peggiori: l'acqua vi si concentra e l'onda lunga si alza e frange, soprattutto con la marea calante, quando la corrente esce contro l'onda che entra. Si passa con l'acqua stanca, quando la corrente si ferma, o con corrente favorevole, mai contro vento e onda insieme.",
                  "La costa fabbrica il suo vento. La brezza di mare nasce da una differenza di calore: nel pomeriggio la terra si scalda, l'aria calda sale e l'aria fresca del mare arriva a sostituirla, a volte a 10 o 15 nodi. Si leva verso mezzogiorno e cala la sera. Di notte la terra si raffredda più in fretta dell'acqua e il movimento si inverte: è la brezza di terra, più debole. Dietro una falesia o una costa alta, l'ombra di vento, la zona in cui il rilievo taglia il vento, lascia una calma ingannevole e vortici per una distanza di molte volte l'altezza dell'ostacolo. Tra due promontori, o in una strettoia, il vento si comprime come l'acqua in un tubo da giardino strizzato e spesso guadagna una forza. Alla punta di un capo gira intorno al rilievo accelerando, a raffiche, poi cala dall'altra parte. Queste zone si vedono dal colore dell'acqua: più scura dove soffia.",
                  "La nebbia si forma quando aria calda e umida passa su un'acqua più fredda: il vapore si condensa in goccioline, come l'appannamento su un vetro freddo. In primavera e a inizio estate è nebbia di avvezione, che arriva con il vento e può durare giorni. In una notte serena e calma è nebbia di irraggiamento, che nasce sulla terra raffreddata, in un estuario o in un porto, e si alza con il sole. I segni: vento debole, aria molto umida, temperatura dell'aria quasi uguale a quella dell'acqua, un bollettino che parla di foschia o visibilità ridotta. A bordo si agisce prima di non vedere più. Si accendono le luci di navigazione, si indossano i giubbotti, si rallenta, si pone una vedetta a prua che non chiacchiera con l'equipaggio e si emette il segnale sonoro della barca a vela in moto: un suono lungo seguito da due brevi, ogni due minuti. Si annota la posizione GPS, si lasciano i canali dove passano le navi e, se la visibilità scende a poche lunghezze di barca, si getta l'ancora fuori rotta.",
                  "L'onda si descrive con tre numeri. L'altezza: dalla cresta al cavo. Il periodo: i secondi tra due creste. La direzione: da dove viene. Il periodo cambia tutto. Un'onda di un metro e mezzo con periodo di 12 secondi è un'onda lunga: la barca sale e scende dolcemente. La stessa altezza con 5 secondi di periodo è un moto ondoso corto, che colpisce lo scafo ogni cinque secondi, scuote l'equipaggio e fa battere la barca. A pari altezza, l'onda lunga porta anche molta più energia: sul basso fondale si alza e frange con forza molto maggiore. L'onda al traverso fa rollare la barca e un frangente può coricarla: si cambia rotta per prenderla a 45 gradi. L'onda in poppa spinge la barca, che plana sulle onde: il timone s'indurisce, la barca può straorzare o abbattere senza preavviso. Si riduce la vela, si tiene saldo il timone e si controlla la velocità.",
                  "La depressione in arrivo si annuncia con la pressione. Il barometro misura la pressione dell'aria in ettopascal, hPa. Un calo lento, un hPa all'ora, annuncia un vento che sale; sei hPa in tre ore, una burrasca vicina. L'ordine dei segni è quasi sempre lo stesso. Prima un'onda lunga venuta da lontano, prima di ogni vento. Poi sottili nuvole bianche in alto, i cirri, poi un cielo velato con un alone attorno al sole. Poi il cielo si ispessisce e si abbassa, il barometro precipita, arriva la pioggia e il vento gira. Tra due perturbazioni, la finestra meteo è il periodo di calma che permette di rientrare o di doppiare un capo. Si misura in anticipo, con il bollettino. Il porto di rifugio si decide prima di partire, con il tempo sereno, non sotto la pioggia: lo si annota, si conosce l'ingresso, a quale ora di marea si può prendere e da quale vento è riparato. Quando arriva l'onda lunga e il barometro cala, non si discute: si va.",
                  ],
            "q": "Navigate in una baia. Il bollettino dà vento da ovest forza 4. In tre ore la pressione passa da 1 018 a 1 012 hPa e arriva un'onda lunga da sud-ovest. Il vostro porto di rifugio ha l'ingresso rivolto a ovest e la marea sta calando. Che cosa fate e perché?",
            "a": "Sei hPa in tre ore: una burrasca è vicina e l'onda lunga che precede il vento lo conferma. Si rientra subito, prima che il vento alzi il mare. L'ingresso è a ovest e la marea calante esce contro l'onda: è il momento peggiore, un mare ripido che frange. Si calcola quindi l'arrivo per l'acqua stanca o l'inizio della marea montante; se non è possibile, si sceglie un altro rifugio, riparato da ovest, deciso in anticipo.",
        },
        "meteo-regate": {
            "t": "Il meteo di regata",
            "p": ["Il vento sull'acqua non è quello del modello. Il modello è un calcolo del computer su una griglia larga diversi chilometri: dà una media, non il vento sotto la prua. Sull'acqua si legge il campo di regata. Tre fonti si incrociano. La banderuola, un piccolo nastro in testa d'albero, mostra da dove viene il vento in quel momento. La raffica è una zona di vento più forte: si vede come una macchia scura sull'acqua, dove la superficie è più increspata, mentre l'acqua chiara e liscia annuncia poco vento. E le altre barche: una vela che sbanda all'improvviso, un concorrente che accelera in lontananza, sono informazioni gratis. Prima del primo segnale si fanno bordi di prova e si annota la rotta di bolina su ciascun bordo con la bussola. È la vostra misura del giorno, molto più affidabile di qualsiasi sito.",
                  "Il vento non soffia mai dritto come un righello: gira. Un'oscillazione è un va e vieni regolare attorno a una direzione media, per esempio dieci gradi a destra e poi dieci a sinistra, ogni cinque-dieci minuti. Una rotazione persistente è un cambiamento duraturo: il vento gira e non torna indietro. Non è la stessa cosa e non si gioca allo stesso modo. Con un'oscillazione si vira quando il vento vi fa perdere: siete scarsi su un bordo e l'altro diventa migliore. Con una rotazione persistente si va dal lato da cui il vento gira, perché lì arriverà per primo. Il lato favorito è quello che si avvicina di più alla boa di bolina. Immaginate una scala: ogni volta che prendete il bordo giusto salite un gradino sugli altri. Scegliere un bordo vuol dire guadagnare quei gradini, e perderli se si sbaglia.",
                  "La costa, gli alberi e gli edifici piegano il vento. L'ombra di vento è la zona sottovento a un ostacolo, dove il vento è debole e disordinato, fino a una distanza di dieci volte l'altezza dell'ostacolo. Una scogliera, una fila di pioppi, un capannone o lo scafo di una nave: si evita di passarci dietro. Al contrario il vento accelera quando è incanalato: tra due isole, lungo una valle, in fondo a un molo, come l'acqua in un tubo che si strozza. L'effetto costa è un cambiamento di vento vicino a terra, dovuto al riscaldamento della terra e all'attrito che frena l'aria al suolo. Il vento qui gira spesso di una ventina di gradi. Infine il rifiuto della costa è il vento che sparisce quando ci si avvicina troppo: si resta intrappolati e si guardano gli altri passare. Si studia il rilievo sulla carta la sera prima e lo si conferma sull'acqua durante il riscaldamento.",
                  "La previsione della sera prima prepara la giornata. Si sceglie una fonte affidabile, spesso il bollettino del servizio meteo ufficiale, e un modello a maglia fine, che divide la regione in quadrati di pochi chilometri, invece di quello del mondo intero. Si rilegge tre volte: la sera prima verso le venti, al mattino al risveglio, e un'ultima volta un'ora prima di mettere in acqua. Se le tre letture concordano la previsione è affidabile; se si contraddicono si tengono due scenari. Al briefing del mattino si conservano cinque cose: direzione del vento, forza media e raffiche, ora del cambiamento, marea, ora in cui possono arrivare groppo o temporale. Il resto è rumore. Si annotano queste cinque righe sul quaderno, sempre allo stesso modo, per poterle confrontare con la realtà dopo.",
                  "Il cielo è uno strumento gratuito. Il cumulo è la nuvola bianca dai contorni netti, a forma di cavolfiore: nasce dall'aria calda che sale, e il vento che scende sotto è spesso più forte del vento del giorno prima. Sotto un cumulo c'è una raffica, che si vede arrivare come una macchia scura sull'acqua. I cumuli allineati in strade segnalano un vento ben stabilito nella loro direzione. Un rullo è una lunga nuvola cilindrica sotto un fronte di groppo: è il segno che sta arrivando un colpo di vento. Il groppo, la nuvola scura che trascina una tenda di pioggia, porta vento più forte, con una rotazione brusca nei minuti prima della pioggia. Una nuvola che gonfia a vista d'occhio verso l'alto annuncia il temporale: non si discute, si rientra. Si guarda il cielo ogni dieci minuti, come si guarda la bussola.",
                  "Il giorno della regata si decide con una griglia scritta prima della partenza. Nessuna decisione a caldo, quando si è stanchi e la partenza si avvicina. La griglia sta in quattro righe. Piano A: il lato del percorso che si vuole giocare, con la ragione. Piano B: cosa si fa se il piano A è sbagliato. Il segnale che fa cambiare idea: un fatto preciso e misurabile, per esempio « se il vento gira di più di quindici gradi a sinistra per dieci minuti, si passa al piano B ». E il limite di sicurezza: la forza del vento oltre la quale si rientra. Dopo la regata si compila il quaderno meteo: cosa era previsto, cosa è successo, il piano giocato e cosa si farebbe diversamente. Una regata senza quaderno non insegna nulla; con venti quaderni si conosce il proprio campo meglio di qualsiasi modello."],
            "q": "Siete sulla linea di partenza. Il vento oscilla di dieci gradi attorno a 230°, ogni sette minuti. Ha appena girato a 240°, e il vento medio del mattino era a 230°. Qual è la prima cosa che fate e quando decidete di cambiare piano?",
            "a": "Si confronta con la media: 240° sono dieci gradi a destra, quindi la fine di un'oscillazione, non una rotazione. Non si abbandona il piano A per questo. Il segnale che fa cambiare idea è fissato in anticipo: se il vento resta a 240° per più di dieci minuti senza tornare verso 230°, non è più un'oscillazione ma una rotazione persistente, e si passa al piano B andando dal lato da cui il vento gira.",
        },
        "balisage": {
            "t": "Segnalamento e fanali",
            "p": ["Il segnalamento guida e avverte dei pericoli. In Europa si segue il sistema IALA, regione A. I segnali laterali bordano un canale; si descrivono nel senso convenzionale, entrando in un porto dal largo.",
                  "Segnale di sinistra: rosso, cilindrico (si lascia a sinistra). Segnale di dritta: verde, conico (si lascia a dritta). Entrando si vede rosso a sinistra e verde a destra; uscendo è il contrario.",
                  "Un segnale cardinale porta il nome del lato dove si trova l'acqua sicura: un cardinale Nord si passa a nord di esso. Nord: nero sopra, giallo sotto; Sud: giallo sopra, nero sotto; Est: nero-giallo-nero; Ovest: giallo-nero-giallo.",
                  "Una {bouee|boa} nera con bande rosse segna un pericolo isolato (si evita ampiamente); una boa a bande verticali rosse e bianche, acque sicure; un segnale giallo, una zona speciale.",
                  "Di notte una barca a vela in navigazione porta una luce rossa a sinistra, una verde a dritta e una bianca a poppa; se è lunga meno di 20 metri, può riunirle in un unico fanale tricolore in testa d'albero. Appena avanza a motore, anche con le vele issate, porta le luci di una nave a propulsione meccanica: con il tricolore spento, mostra i fanali laterali, il fanale di poppa e un «fanale di testa d'albero», una luce bianca rivolta in avanti (settore di 225°) che non è per forza in cima all'albero. Sotto i 12 metri, una luce bianca visibile a 360° può sostituire il fanale di testa d'albero e quello di poppa; i fanali laterali restano accesi."],
            "q": "Rientrate in porto dal largo e vedete una boa rossa cilindrica. Da che lato la lasciate?",
            "a": "A sinistra (rosso a sinistra entrando).",
        },
        "abordage": {
            "t": "Evitare l'abbordaggio in mare (COLREG)",
            "p": ["Il COLREG è il regolamento internazionale del 1972 per prevenire gli abbordi in mare (RIPAM in francese). Si applica a tutte le navi, barche a vela comprese; durante una regata le regole di regata governano i concorrenti tra loro (capitoli da 9 a 11).",
                  "Tre doveri precedono ogni regola di precedenza: vigilare (regola 5), riconoscere il rischio di collisione — se il rilevamento di una nave che si avvicina non cambia, il rischio esiste (regola 7) — e agire presto e con decisione (regola 8).",
                  "Ricordate due ruoli: la nave che deve tenersi fuori rotta manovra presto e con decisione; l'altra mantiene rotta e velocità finché la prima agisce.",
                  "In sintesi, a vela: vento da lati diversi, lascia strada chi lo riceve da sinistra; dallo stesso lato, chi è sopravento; chi raggiunge lascia strada; una barca a motore lascia strada a una a vela."],
            "q": "Due barche a vela si incrociano in mare, fuori regata. La prima riceve il vento da dritta, la seconda da sinistra. Quale lascia strada, secondo quale regola?",
            "a": "Quella che riceve il vento da sinistra lascia strada (COLREG 12 a) i)).",
        },
        "depart": {
            "t": "Regata: la partenza e il percorso",
            "p": ["Una regata è organizzata dal {comite-de-course|comitato di regata}, che dalla sua {bateau-comite|barca comitato} dispone la {ligne-de-depart|linea di partenza}: lo spazio tra la barca comitato e una {marque-de-depart|boa di partenza}. Prima del {signal-de-depart|segnale di partenza} si resta sul lato pre-partenza della linea.",
                  "Se al segnale una parte dello scafo di una barca è sul lato percorso della linea, è una {faux-depart|partenza anticipata}: deve tornare e ripartire. Se il comitato non può identificare le barche, può segnalare un {rappel-general|richiamo generale}. Attenzione: con la bandiera U o la bandiera nera (RRS 30.3 e 30.4) non c'è richiamo individuale; una barca identificata con una parte dello scafo, nell'ultimo minuto, nel triangolo formato dalle estremità della linea e dalla prima boa è squalificata senza udienza, e tornare indietro non cambia nulla. Se la partenza viene ripetuta, la squalifica decade con la bandiera U, ma non con la bandiera nera.",
                  "Il {parcours|percorso}, descritto nelle istruzioni di regata, in genere è: partenza, risalita fino alla {bouee-au-vent|boa di bolina}, discesa verso la {bouee-sous-le-vent|boa di poppa} o una {porte|porta}, a volte più giri, poi {arrivee|arrivo} sulla {ligne-d-arrivee|linea d'arrivo}."],
            "q": "Alla vostra partenza il comitato issa la bandiera X con un suono. Cosa significa per voi e cosa fate?",
            "a": "È un richiamo individuale (RRS 29): almeno una barca deve tornare, non necessariamente la vostra. Vi riguarda se al segnale una parte del vostro scafo era sul lato percorso, o se dovete ancora rispettare la regola 30.1 (bandiera I). In tal caso tornate finché tutto lo scafo è sul lato pre-partenza (passando da un prolungamento della linea se si applica la regola 30.1) e poi attraversate la linea; finché non l'avete fatto, non siete partiti.",
        },
        "priorites": {
            "t": "Regata: le precedenze",
            "p": ["In regata la parte 2 delle {regles-de-course|regole di regata} dice chi deve lasciare strada a chi. Bastano due nozioni: la mura (capitolo 2) e l'ingaggio. Una barca è «a poppavia» dell'altra quando il suo scafo è interamente dietro una linea perpendicolare all'asse dell'altra, passante per il suo punto più arretrato; altrimenti le barche sono in ingaggio.",
                  "Si leggono le regole in ordine: mure opposte (10); stessa mura, in ingaggio (11) o no (12). La virata (13) viene prima. Le regole da 14 a 17 limitano i diritti delle regole da 10 a 13.",
                  "Una barca con {priorite|diritto di rotta} può tenere la rotta, ma non deve cambiarla senza lasciare all'altra lo spazio per allontanarsi. Se si ritiene che una regola sia stata infranta, si può segnalarlo: è la {protestation|protesta}."],
            "q": "A è con mure a dritta, B con mure a sinistra; le rotte convergono. B vede che A non cambia rotta. Chi lascia strada, secondo quale regola? Cosa deve fare A se vede che B non si scosta?",
            "a": "B lascia strada (RRS 10). A, pur con diritto di rotta, deve evitare il contatto appena è chiaro che B non si scosta (RRS 14).",
        },
        "marques": {
            "t": "Regata: boe, ostacoli e penalità",
            "p": ["Alle boe il gioco si stringe. La zona è il cerchio di tre lunghezze di scafo attorno alla boa. Quando due barche devono lasciare la boa dallo stesso lato e una è nella zona, si applica la regola 18.",
                  "Lo spazio alla boa è lo spazio per navigare fino alla boa e poi girarla dal lato richiesto. Gli ostacoli (uno scoglio, una barca all'ancora…) hanno regole proprie (19 e 20).",
                  "Una barca che pensa di aver infranto una regola può esonerarsi in acqua, senza attendere: esegue una {penalite|penalità} di due {tour-de-penalite|giri} (uno solo per la regola 31). Altrimenti l'altra barca può protestare e una {jury|giuria} decide dopo la regata.",
                  "Qualunque sia la regola, prevale lo spirito sportivo: non si vince barando."],
            "q": "Due barche in ingaggio arrivano a una boa da lasciare a sinistra; A è all'interno, B all'esterno, e una è nella zona. Chi deve dare spazio alla boa?",
            "a": "B, la barca esterna, dà ad A, interna, lo spazio alla boa (RRS 18).",
        },
        "securite": {
            "t": "Sicurezza in mare",
            "p": ["Prima di partire: leggere il {bulletin-meteo|bollettino meteo}, controllare il materiale, dire a qualcuno l'ora prevista di rientro. A bordo ognuno ha un giubbotto di salvataggio adatto, indossato quando le condizioni lo richiedono.",
                  "Tre livelli di chiamata VHF, sul canale 16 (ascolto di soccorso): MAYDAY (detto tre volte) per un pericolo grave e imminente; PAN PAN per un'urgenza senza pericolo immediato; SÉCURITÉ per un avviso di navigazione o meteo.",
                  "In Francia il soccorso in mare è coordinato dai CROSS, raggiungibili sul canale 16 o, da un cellulare, al 196.",
                  "{homme-a-la-mer|Uomo a mare}: gridare «uomo a mare», lanciargli un salvagente, indicare una persona che non lo perda mai di vista, poi dare l'allarme. Esistono più metodi di recupero: impararne uno in pratica, con un istruttore."],
            "q": "Quando si usa MAYDAY, e quando PAN PAN?",
            "a": "MAYDAY: pericolo grave e imminente per una persona o la barca. PAN PAN: urgenza senza pericolo immediato, ad esempio un'avaria di cui si ha il controllo.",
        },
    },
    "revision": [
        ("Fate rotta al 270° (ovest) con vento da nord. Quale andatura, quale mura?", "Il nord è alla vostra destra: il vento arriva da dritta, perpendicolare — è il traverso, mure a dritta."),
        ("L'escursione di marea è 8 m. Di quanto sale l'acqua durante la terza ora di flusso?", "3/12 di 8 m = 2 m."),
        ("Due barche a vela sono sulla stessa mura; A è sopravento a B. Chi lascia strada, in mare fuori regata e poi in regata?", "A, in entrambi i casi: COLREG 12 a) ii) in mare, RRS 11 in regata (barche in ingaggio)."),
        ("Quale segnale laterale si lascia a dritta entrando in porto? E cosa si dice in VHF per un pericolo grave e imminente?", "Quello verde, conico. «MAYDAY», tre volte, sul canale 16."),
    ],
}

TEXTES["es"] = {
    "titre": "Curso teórico de vela",
    "desc": "Un curso teórico de vela gratuito en {n} capítulos: vocabulario, rumbos, derrota, mareas, meteorología, balizamiento, COLREG y reglas de regata (RRS 2025-2028), con ejercicios corregidos.",
    "h1": "Curso teórico de vela",
    "intro": "Un curso completo y gratuito, del vocabulario del barco a las nociones básicas de una titulación costera, en {n} capítulos. Cada capítulo solo supone los anteriores: léelos en orden. Cada regla se cita con su número y título exactos, con lo que obliga; cada capítulo termina con un ejercicio corregido, y el curso con cuatro preguntas de repaso. No se pide ninguna inscripción.",
    "sommaire": "Índice — {n} capítulos", "chap": "Capítulo", "regles": "Reglas citadas", "exo": "Ejercicio", "corr": "Corrección",
    "haut": "↑ Índice", "rev": "Repaso del curso", "rev_intro": "Cuatro preguntas que retoman todo el curso.", "schema": "Esquemas",
    "note": "Fuentes: Racing Rules of Sailing 2025-2028 (World Sailing, {lien}); COLREG 1972 (OMI), con los títulos del texto inglés oficial; balizamiento AISM/IALA, región A. Estos resúmenes no sustituyen a los textos, que prevalecen; los casos particulares no se tratan y el curso no sustituye ni una formación práctica ni el examen.",
    "regles_texte": {
        "rrs:10": "Cuando dos barcos están en amuras opuestas, el barco de amura de babor se mantiene separado del barco de amura de estribor.",
        "rrs:11": "Cuando dos barcos están en la misma amura y con solape, el barco de barlovento se mantiene separado del de sotavento.",
        "rrs:12": "Cuando dos barcos están en la misma amura y sin solape, el barco que está por la popa se mantiene separado del que está por delante.",
        "rrs:13": "Tras pasar por la proa al viento, un barco se mantiene separado de los demás hasta que navega de ceñida; durante ese tiempo no se le aplican las reglas 10, 11 y 12.",
        "rrs:14": "Un barco evita el contacto con otro si es razonablemente posible; aunque tenga derecho de paso, debe actuar en cuanto sea claro que el otro no se mantiene separado.",
        "rrs:15": "Cuando un barco adquiere el derecho de paso, primero deja al otro espacio para mantenerse separado, salvo que lo adquiera por una acción del otro.",
        "rrs:16": "Cuando un barco con derecho de paso cambia de rumbo, deja al otro espacio para mantenerse separado.",
        "rrs:17": "Si un barco que estaba por la popa pasa a tener solape a menos de dos esloras a sotavento de un barco en la misma amura, no debe navegar más alto que su rumbo propio, salvo que pase prontamente por la popa del otro.",
        "rrs:18": "Cuando los barcos deben dejar una baliza por el mismo lado y uno de ellos está en la zona (tres esloras), el barco exterior, si tienen solape, da espacio en la baliza al interior.",
        "rrs:19": "Cuando barcos con solape pasan un obstáculo, el barco exterior da al interior espacio para pasar entre él y el obstáculo.",
        "rrs:20": "Un barco que se acerca a un obstáculo puede llamar para tener espacio para virar; el barco llamado vira enseguida o responde «Vira», y luego deja ese espacio.",
        "rrs:44": "Un barco que pueda haber infringido una regla de la parte 2 o la regla 31 puede exonerarse haciendo prontamente una penalización de dos giros (cada giro incluye una virada y una trasluchada) tras separarse de los demás; basta un giro para la regla 31; si causó daño grave u obtuvo una ventaja significativa, la penalización es retirarse.",
        "rrs:2": "Los barcos y sus propietarios compiten según los principios reconocidos de deportividad y juego limpio; un barco solo es penalizado por esta regla si queda claramente establecido que los infringió.",
        "rrs:1": "Un barco o competidor presta toda la ayuda posible a toda persona o buque en peligro.",
        "rrs:26": "La salida sigue una secuencia de señales: atención cinco minutos antes de la señal de salida (salvo otro plazo fijado por el anuncio de regata o las instrucciones de regata), preparación cuatro minutos antes, retirada de la bandera de preparación un minuto antes, salida a cero; valen las señales visuales, no el sonido.",
        "rrs:29": "Si en su señal de salida alguna parte del casco de un barco está en el lado del recorrido de la línea, o si un barco debe cumplir la regla 30.1, el comité iza la bandera X con un sonido (llamada individual), salvo cuando se aplica la regla 30.3 o 30.4. Si no puede identificar a los barcos en falta o ha habido un error en el procedimiento, puede señalar una llamada general (Primer Sustituto con dos sonidos).",
        "rrs:30": "Cuando se ha izado la bandera I, un barco que tenga alguna parte del casco en el lado del recorrido de la línea de salida o de una de sus prolongaciones durante el último minuto antes de su señal de salida debe, antes de salir, pasar por una prolongación de la línea hasta tener todo el casco en el lado de pre-salida (regla 30.1).",
        "rrs:28": "Un barco sale, navega el recorrido descrito en las instrucciones de regata y llega.",
        "rrs:31": "Durante la regata, un barco no toca una baliza de salida antes de salir, una baliza que empieza, limita o termina el tramo que navega, ni una baliza de llegada después de llegar.",
        "col:5": "Todo buque mantendrá en todo momento una vigilancia adecuada, visual y auditiva, por todos los medios disponibles.",
        "col:7": "Un buque empleará todos los medios disponibles para determinar si existe riesgo de abordaje; en caso de duda se considerará que existe, en particular si la demora de un buque que se aproxima no varía apreciablemente.",
        "col:8": "Una maniobra para evitar el abordaje será franca, hecha con amplia antelación y suficientemente grande para ser vista por el otro buque; se evitará una serie de pequeños cambios.",
        "col:12": "Dos veleros: si cada uno recibe el viento por una banda distinta, el que lo recibe por babor se mantiene apartado de la derrota del otro; si ambos lo reciben por la misma banda, el de barlovento se mantiene apartado del de sotavento.",
        "col:13": "Todo buque que alcance a otro se mantendrá apartado de su derrota; alcanza el que llega desde más de 22,5° por detrás del través del otro.",
        "col:14": "Dos buques de propulsión mecánica que se encuentran de proa cambian cada uno su rumbo a estribor y se cruzan por babor.",
        "col:15": "Dos buques de propulsión mecánica con rumbos que se cruzan: el que ve al otro por su costado de estribor se mantiene apartado y, si es posible, evita cruzar por delante de él.",
        "col:16": "El buque que debe mantenerse apartado actúa lo antes posible y con decisión para pasar bien separado.",
        "col:17": "El buque que no debe apartarse mantiene su rumbo y velocidad; puede maniobrar en cuanto sea evidente que el otro no se aparta, y debe hacerlo si el abordaje ya no puede evitarse solo con la maniobra del otro.",
        "col:18": "Un buque de propulsión mecánica en navegación se mantiene apartado de la derrota de un buque de vela (y de un buque sin gobierno, con capacidad de maniobra restringida o que pesca).",
        "col:25": "Un buque de vela en navegación muestra luces de costado (roja a babor, verde a estribor) y una luz de alcance blanca.",
    },
    "ch": {
        "vocabulaire": {
            "t": "El barco y su vocabulario",
            "p": ["Un velero se describe por sus partes. El {coque|casco} es el cuerpo del barco; la {etrave|proa} es su parte delantera, la {etambot|popa} la trasera. La {pont|cubierta} lo cubre, y la {cockpit|bañera} es donde uno se sienta para gobernar.",
                  "Mirando hacia proa, {babord|babor} está a la izquierda (luz roja, de noche) y {tribord|estribor} a la derecha (luz verde).",
                  "El {mat|mástil} lleva las velas: la {grand-voile|mayor}, fijada al mástil y a la {bome|botavara}, y a proa el {foc|foque} o el {genois|génova}. Se izan con las {drisse|drizas} y se regulan con las {ecoute|escotas}. A bordo, una cuerda se llama {bout|cabo}.",
                  "Bajo el agua, la {quille|quilla} limita la deriva y su {lest|lastre} endereza el barco; el {safran|timón}, accionado por la {barre|caña}, lo dirige."],
            "q": "Estás al timón y miras hacia la proa. ¿De qué lado está estribor y qué color de luz lleva de noche?",
            "a": "A la derecha; la luz de estribor es verde (babor, a la izquierda, lleva la luz roja).",
        },
        "vent": {
            "t": "El viento y los rumbos",
            "p": ["El viento se nombra por el punto de donde viene: un viento del norte sopla hacia el sur. El lado de donde viene es {au-vent|barlovento}; el lado opuesto, {sous-le-vent|sotavento}.",
                  "Un velero no puede avanzar de cara al viento: a cada lado de esa dirección, unos 45 grados, se extiende la {zone-de-non-vent|zona sin viento}. Avanza en todas las demás direcciones, llamadas {allure|rumbos}.",
                  "Del más cercano al viento al más alejado: la {pres|ceñida} (unos 45° del viento), el {bon-plein|ceñida holgada}, el {travers|descuartelar o través} (90°), el {largue|largo} (unos 120° a 135°) y el {vent-arriere|empopada} (180°).",
                  "La amura dice por qué lado llega el viento: {tribord-amures|amura de estribor} si llega por la derecha del barco, {babord-amures|amura de babor} por la izquierda.",
                  "A bordo se siente el {vent-apparent|viento aparente}, suma del {vent-reel|viento real} y del viento creado por el avance del barco; parece venir más de proa que el real."],
            "q": "El viento llega por la derecha, perpendicular al eje del barco. ¿Qué rumbo y qué amura?",
            "a": "El través, amura de estribor (el viento llega por estribor).",
        },
        "manoeuvres": {
            "t": "Regular las velas y maniobrar",
            "p": ["Las velas se regulan según el rumbo: se {border|cazan} (se tira de la escota) para ir hacia el viento, se {choquer|lascan} (se suelta) para alejarse. Una vela que {faseyer|flamea} está demasiado lascada.",
                  "Para cambiar de dirección: {lofer|orzar} es acercarse al viento; {abattre|arribar} es alejarse.",
                  "{virer|Virar} por avante es hacer pasar la proa por el viento; se avisa a la tripulación con «{pare-a-virer|listos para virar}». {empanner|Trasluchar} es hacer pasar la popa por el viento: la botavara cruza el barco, y es peligroso; se avisa «{pare-a-empanner|listos para trasluchar}» y se atiende a {attention-a-la-bome|cuidado con la botavara}.",
                  "Cuando el viento aumenta, el barco {gite|escora} más: se lascan las escotas, se orza suavemente, o se {prendre-un-ris|toma un rizo}, es decir, se reduce la superficie de la mayor."],
            "q": "El viento aumenta y el barco escora demasiado. Cita dos acciones para aliviarlo.",
            "a": "Lascar las escotas (sobre todo la de la mayor) y tomar un rizo; también se puede orzar un poco para que las velas trabajen menos.",
        },
        "cap": {
            "t": "Rumbo, distancia y carta",
            "p": ["El {cap|rumbo} es la dirección del barco, en grados de 0 a 360 desde el norte: 090° es este, 180° sur, 270° oeste.",
                  "El {noeud-vitesse|nudo} es la unidad de velocidad: una milla náutica por hora. Una milla son 1 852 metros, un minuto de latitud, que se lee en la escala vertical de la carta. Distancia = velocidad × tiempo.",
                  "La aguja da el rumbo de aguja. Corregido del desvío (propio del barco) da el rumbo magnético; corregido de la declinación (diferencia entre norte magnético y norte verdadero, indicada en la carta) da el rumbo verdadero, la dirección del eje del barco respecto al norte verdadero. Para llegar a un punto, se traza en la carta la derrota que hay que seguir sobre el fondo; de ella se deduce el rumbo verdadero que hay que mantener, teniendo en cuenta la corriente y el abatimiento. Una declinación oeste cuenta como negativa: verdadero = magnético + declinación.",
                  "El viento empuja el barco de lado y lo aparta de la dirección hacia la que apunta: es el {derive|abatimiento}, la deriva debida al viento; la trayectoria seguida respecto al agua se llama derrota de superficie. La corriente, en cambio, desplaza la masa de agua, y el barco con ella. Al combinar la derrota de superficie y la corriente, cada una con su dirección y su velocidad, se obtiene la {route-fond|derrota sobre el fondo}, la ruta realmente seguida sobre el fondo, que puede ser distinta del rumbo."],
            "q": "Navegas a 6 nudos. ¿Cuánto tardas en recorrer 15 millas?",
            "a": "15 ÷ 6 = 2,5 horas, es decir 2 h 30.",
        },
        "marees": {
            "t": "Mareas y corrientes",
            "p": ["La {maree|marea} es la subida y bajada del mar, unas dos veces al día. El mar sube durante el {flot|flujo} hasta la {pleine-mer|pleamar}, luego baja durante el {jusant|reflujo} hasta la {basse-mer|bajamar}. Pasan unas seis horas entre pleamar y bajamar.",
                  "La {marnage|amplitud de marea} es la diferencia de altura entre pleamar y bajamar. En la {etale|estoa}, en el momento del cambio, casi no hay {courant|corriente} de marea.",
                  "La regla de los doceavos estima la altura durante la marea: de la amplitud, el agua sube 1/12 la primera hora, 2/12 la segunda, 3/12 la tercera, 3/12 la cuarta, 2/12 la quinta, 1/12 la sexta.",
                  "La corriente de marea lleva al barco: favorable, ayuda; contraria, frena. Cuando la corriente va contra el viento, el mar se vuelve más corto y picado."],
            "q": "La amplitud es de 6 m. ¿Cuánto ha subido el agua tras dos horas de flujo?",
            "a": "1/12 + 2/12 = 3/12, es decir 1/4 de 6 m: 1,5 m.",
        },
        "meteo": {
            "t": "La meteorología",
            "p": ["La escala de {beaufort|Beaufort} clasifica el viento de 0 a 12: fuerza 4 = 11 a 16 nudos, fuerza 6 = 22 a 27 nudos, fuerza 8 = 34 a 40 nudos (temporal). Más allá de fuerza 6, navegar requiere experiencia.",
                  "Un {anticyclone|anticiclón} es una zona de altas presiones (sobre unos 1 013 hPa): tiempo estable, viento flojo. Una {depression|depresión} es una zona de bajas presiones: nubes, lluvia, viento más fuerte. En el hemisferio norte el viento gira en sentido horario alrededor de un anticiclón y antihorario alrededor de una depresión.",
                  "Antes de salir se lee el {bulletin-meteo|parte meteorológico}: viento medio, {rafale|rachas}, estado de la mar. Un {grain|chubasco} es una racha breve con lluvia; la {orage|tormenta} obliga a volver.",
                  "Cerca de la costa, en verano, la {brise-de-mer|brisa de mar} sopla por la tarde hacia tierra; la {brise-de-terre|brisa de tierra} sopla de noche hacia el mar. La {houle|mar de fondo} es una ola larga venida de lejos; el {clapot|mar picada} es una mar corta y desordenada."],
            "q": "El parte anuncia «viento fuerza 6, rachas a 8». Convierte la fuerza 6 a nudos y di qué significa la fuerza 8.",
            "a": "Fuerza 6: 22 a 27 nudos. Fuerza 8: 34 a 40 nudos, un temporal — a evitar para una tripulación principiante.",
        },
        "meteo-offshore": {
            "t": "El tiempo en alta mar",
            "p": ["Mar adentro desaparece todo lo que os protegía cerca de la costa: ni parte costero cada tres horas por VHF (la radio de a bordo de corto alcance), ni puerto donde refugiarse antes de que el viento role. Una travesía dura de tres a diez días o más, y la previsión deja de ser un servicio que se escucha para convertirse en un recurso que se lleva a bordo, como el agua o el gasóleo. Antes de largar amarras se llena el barco de cartas de viento para diez días, sabiendo ya cuándo se sustituirán por otras nuevas. Una previsión envejece deprisa: cuanto más vieja, más miente. La pregunta del navegante cambia: ya no «¿qué tiempo hará mañana?», sino «¿de qué estoy seguro, y hasta cuándo?».",
                  "El archivo GRIB es el vehículo de ese recurso: un archivo binario muy compacto que contiene, para cada punto de una cuadrícula puesta sobre la carta, el valor previsto del viento, la presión y a veces olas, corriente o nubes, para cada paso de tiempo (cada tres o seis horas). Se elige una zona, por ejemplo veinte grados por veinte, una resolución, los parámetros y un horizonte, es decir, hasta qué hora futura llega la previsión. El tamaño depende de esas elecciones: viento y presión a tres días caben en unas decenas de kilobytes; viento, olas y corriente a diez días, en unos cientos. Ese tamaño decide si el archivo pasa por un enlace satelital lento. Cada modelo se actualiza por ciclos llamados «runs», cuatro veces al día los principales: se descarga el más reciente y se anota siempre su hora de emisión, porque un GRIB sin hora no sirve de nada.",
                  "Un GRIB es solo la salida de un modelo, y hay varios modelos globales. Cada uno corta la atmósfera en una cuadrícula de cuadrados, su malla: cuanto más pequeños, más fino el detalle. El GFS estadounidense (NOAA) tiene una malla de unos 25 kilómetros y prevé hasta dieciséis días, pero solo los siete o diez primeros son fiables. El IFS del centro europeo ECMWF tiene una malla de unos nueve kilómetros y fama de aguantar mejor a diez días. El ICON alemán (DWD) tiene una malla de trece kilómetros y se detiene hacia los siete días y medio. Los tres tienen tendencias conocidas: una malla ancha suaviza las rachas y subestima el viento fuerte en un paso estrecho, por ejemplo junto a un cabo. Sobre todo, cuando dos modelos discrepan no es un problema: es una información. Como dos amigos que dan caminos distintos al mismo puerto, su desacuerdo dice que ese día la atmósfera es inestable, así que conviene guardar margen.",
                  "Los conjuntos (ensembles) llevan la idea más lejos: el modelo se lanza de veinte a cincuenta veces con diminutas variaciones iniciales, y cada lanzamiento se llama miembro. Si los miembros van juntos, la previsión es fiable; si se abren en abanico, no. Esa dispersión mide la confianza y se lee en un meteograma de conjunto: una curva por miembro, con el haz ensanchándose con el tiempo. Cuidado con la media: si la mitad de los miembros pasa la borrasca al norte de vuestra ruta y la otra mitad al sur, la media anuncia un viento moderado que nadie vivirá. Es la ruta que rodea una isla pasando por el medio, sobre las rocas. Incluso el escenario mediano puede mentir. Se lee, pues, todo el abanico, se identifica el peor escenario plausible y se decide si barco y tripulación lo aguantan.",
                  "En la carta de presión hay que reconocer lo que llega dentro de treinta y seis horas. Una borrasca es un centro de baja presión, que se reconoce por las isobaras (líneas de igual presión, en hectopascales) apretadas: cuanto más juntas, más viento. El frente cálido llega primero: el barómetro baja, el cielo se vela de cirros y luego se cierra, llega la lluvia, y en el hemisferio norte el viento rola hacia la derecha. El frente frío le sigue: una línea de chubascos, un viento que cambia de golpe y refresca, luego cielo claro y presión en ascenso. En los trópicos el cuadro cambia: los alisios son vientos regulares del nordeste (al norte del ecuador) o del sudeste (al sur), de quince a veinticinco nudos, que se siguen durante días. Se encuentran en la zona de convergencia intertropical, las calmas ecuatoriales, una banda de calmas y chubascos violentos hacia 5° norte, que se cruza por donde es más estrecha.",
                  "Recibir el tiempo sin red es un arte aparte. En HF (onda corta, alcance de miles de millas) se capta gratis el weatherfax, cartas emitidas como imágenes por estaciones como Northwood o Pinneberg: hacen falta un receptor, un decodificador y paciencia, y las cartas son análisis, no archivos que se puedan ampliar. Por satélite Iridium, un teléfono o una caja envía y recibe correo comprimido: se pide un GRIB por correo a un servidor automático que responde en pocos minutos, por unos euros el megabyte y con la velocidad de un módem de los años noventa. El correo por HF es lentísimo pero funciona en todas partes. El NAVTEX es un receptor que imprime avisos de seguridad y partes en una frecuencia fija, pero su alcance apenas pasa de doscientas o trescientas millas: mar adentro calla, y otro servicio por satélite, SafetyNET, difunde los avisos. Lo que no funciona: contar con el 4G pasadas unas millas, o con un solo medio. Se llevan dos fuentes, se prueban antes de salir y se anota lo que habían previsto."],
            "q": "El GRIB de ayer anunciaba viento del suroeste de 25 nudos dentro de 48 horas. Esta mañana un segundo modelo dice 40 nudos a la misma hora. ¿Qué hacéis?",
            "a": "No se elige uno al azar ni se hace la media. El desacuerdo es una información: la atmósfera es inestable. Se comprueba la hora de emisión de los dos archivos, se mira el conjunto para estimar la dispersión y se prepara el barco para el escenario más duro (40 nudos): velas rizadas con antelación, ruta lejos de la zona, plan de repliegue.",
        },
        "meteo-lac": {
            "t": "El tiempo en el lago",
            "p": [
                "Un lago no tiene marea ni mar de fondo del océano: la ola que se ve es la que el viento fabrica allí mismo, y cae casi en cuanto cae él. El espejo de agua es estrecho, a menudo de cuatro o cinco kilómetros, y relieves de mil metros lo bordean a dos kilómetros de la orilla. Ese relieve es un segundo motor: calienta, enfría, canaliza el viento o lo corta. Imagine una bañera rodeada de muros: el agua se queda plana o se agita de golpe, según lo que hagan los muros. Por eso la previsión de la víspera casi no dice nada de la tarde. Da el viento medio de una región, es decir, el tipo de día: viento establecido, brisa o tormenta. La hora exacta y el lugar preciso se leen allí mismo, a orillas del agua.",
                "La brisa es el motor del lago. Una brisa térmica es un viento nacido de una diferencia de temperatura. Por la mañana, agua y tierra están más o menos a la misma temperatura y el lago está plano. Luego el sol calienta las laderas y el valle mucho más deprisa que el agua: el aire caliente sube y el aire más fresco del lago ocupa su lugar. Es el viento de valle, que remonta hacia los relieves. Se levanta hacia las once o el mediodía, culmina entre las tres y las cuatro de la tarde, a menudo entre ocho y quince nudos, y cae cuando baja el sol. Por la noche el movimiento a veces se invierte: el aire enfriado en las laderas vuelve a bajar hacia el agua; en el Lemán, el que baja del Jura se llama joran. Hay que distinguirlo del viento de gradiente, el que dibuja el mapa de presión a gran escala, como la bise, el viento del nordeste que sopla horas sobre todo el lago, de día y de noche. El viento de gradiente tiene una duración, la brisa tiene un horario: cuando el primero es fuerte, aplasta a la segunda.",
                "Las orillas retuercen el viento. Bajo un cabo el aire tiene que rodear la punta y se estrecha, como el agua en una manguera pellizcada: en unos centenares de metros el viento gana a veces una fuerza. Detrás de una orilla alta (acantilado, bosque, ciudad) ocurre lo contrario: la sombra de viento es la zona, a sotavento de un obstáculo, donde el viento se debilita y se desordena. Se extiende de diez a quince veces la altura del obstáculo, y una colina de cien metros puede dejar más de un kilómetro de agua muerta frente a su orilla. Por último, la racha de barranco: el aire frío de las laderas corre como agua por el cauce de un barranco y desemboca de golpe en el lago. Se la ve venir como una mancha oscura sobre el agua, y llega con veinte grados de giro y diez nudos más. Antes de acercarse a una orilla, se buscan en la carta cabos, barrancos y valles perpendiculares a la orilla.",
                "La tormenta del final de la tarde nace del calor y la humedad acumulados durante el día. El aire caliente sube muy alto y forma un cumulonimbo, una nube enorme que puede superar los diez kilómetros de altura. En un lago de montaña suele llegar entre las cuatro y las siete de la tarde, tras un día bochornoso. Tres señales se ven unos cuarenta minutos antes. Una: un cúmulo que crece hacia arriba como una torre, con la base oscura y la cima aplanada en yunque. Dos: el viento cae, el aire se vuelve pesado, y luego de la nube llega un viento frío y brutal, a veces contrario a la brisa, antes de la lluvia. Tres: un estruendo lejano o relámpagos; se cuentan los segundos entre el relámpago y el trueno, tres segundos son un kilómetro. A la primera señal no se discute: rumbo al puerto, velas reducidas, chalecos puestos. La tripulación sentada y baja, lejos del mástil y los obenques. No se intenta cruzar por delante de la nube y no se coloca uno a sotavento de un acantilado.",
                "La previsión que de verdad sirve combina un modelo y los ojos. AROME es el modelo de Météo-France con malla de 1,3 kilómetros: divide el país en cuadros de 1,3 kilómetros de lado y se recalcula varias veces al día. Ve los grandes relieves, los valles, el principio de la brisa y el momento en que se forma una tormenta. No ve un cabo de trescientos metros, un barranco ni la sombra de viento de una hilera de árboles. Ningún modelo resuelve el viento a quinientos metros: a esa escala decide lo local. Se completa con las estaciones, anemómetros a orillas del agua que dan el viento medido cada diez minutos. Se miran las webcams de los puertos, que muestran el estado del agua. Se llama al club o a la capitanía, y se pregunta a los regatistas del lugar, que navegan aquí desde hace veinte años: saben lo que ninguna carta dice. Se cruzan siempre al menos tres fuentes antes de cargar el barco.",
                "Decidir es elegir entre tres respuestas. Salir: el parte, las estaciones y el cielo cuentan la misma historia y no se anuncia tormenta. Acortar: queda una duda, por ejemplo un cúmulo que se hincha sobre la cresta antes del mediodía; se queda uno cerca del puerto, da bordos cortos y fija la hora de regreso antes de salir, no cuando está cansado. Volver: la primera señal de tormenta, o un viento establecido por encima del límite que uno se ha puesto. Queda la hora de la mirada. Hasta la botadura se mira la pantalla: lleva veinte o treinta minutos de retraso, pero prepara el día. Una vez en el agua, sobre todo pasadas las tres, decide el cielo, no el teléfono: el cielo está en directo. Se levanta la cabeza cada diez minutos, como se mira el compás.",
            ],
            "q": "Son las 16:10 en un lago de montaña. El parte anunciaba una brisa térmica de diez nudos y un riesgo de tormenta bajo. El viento cae de golpe, el aire se vuelve pesado y un cúmulo sobre la cresta se ha elevado como una torre oscura. ¿Qué hace, y por qué ahora mismo?",
            "a": "Se vuelve de inmediato. El viento que cae, el aire pesado y el cúmulo que sube como una torre son las señales que preceden a la tormenta unos cuarenta minutos: es el momento de actuar, no de esperar al trueno. Se reduce la vela, se ponen los chalecos, se sienta a la tripulación baja y lejos del mástil, y se pone rumbo al puerto. El parte indicaba riesgo bajo, pero da una media regional: el cielo, en cambio, está en directo.",
        },
        "meteo-cotier": {
            "t": "El tiempo costero",
            "p": ["El parte costero es el texto que el servicio meteorológico publica para la franja de mar hasta 20 millas de la costa. Se lee en línea, se oye por la VHF (la radio de a bordo) y el NAVTEX, un receptor que imprime los avisos marítimos, lo recibe sin línea telefónica. Para las próximas 24 horas da el viento medio en fuerza Beaufort, el mar, la visibilidad y la tendencia. Lo que dice: una media sobre una zona de decenas de millas de costa. Lo que calla: el viento en su bahía, la hora exacta de un chubasco, el mar sobre un bajo de marea. Es como la temperatura media de un país: no dice si hace frío en su puerta. Por eso se contrasta: el parte de la mañana con el de la víspera, el cielo que se ve, una segunda fuente, y la VHF durante la salida, que emite los avisos de temporal en cuanto salen. Un parte de fuerza 5 puede esconder fuerza 7 al fondo de un estrecho.",
                  "La corriente de marea es el río de agua que la marea empuja a lo largo de la costa. Cuando va en el mismo sentido que el viento, el mar se alarga y se aplana. Cuando va contra el viento, frena el pie de cada ola, que se levanta: el mar se vuelve corto y empinado, y el mar picado, un mar corto y desordenado, puede romper un barco que lo ataca demasiado rápido. Imagine una cinta de correr que viene hacia usted: cuanto más rápida, más bruscos son sus pasos. El paso, un canal estrecho entre dos islas o dos bancos, y la barra, un fondo de arena o roca poco profundo ante la entrada de un puerto, son los peores sitios: el agua se concentra allí y la mar de fondo se levanta y rompe, sobre todo en la vaciante, cuando la corriente sale contra la mar que entra. Se pasa en la estoa, el momento en que la corriente se detiene, o con corriente favorable, nunca contra viento y mar a la vez.",
                  "La costa fabrica su propio viento. La brisa de mar nace de una diferencia de calor: por la tarde la tierra se calienta, el aire caliente sube y el aire fresco del mar viene a sustituirlo, a veces a 10 o 15 nudos. Se levanta hacia mediodía y cae por la tarde. De noche la tierra se enfría más rápido que el agua y el movimiento se invierte: es la brisa de tierra, más débil. Detrás de un acantilado o una costa alta, la sombra de viento, la zona donde el relieve corta el viento, deja una calma engañosa y remolinos a una distancia de varias veces la altura del obstáculo. Entre dos cabos, o en un estrecho, el viento se comprime como el agua en una manguera pellizcada y a menudo gana una fuerza. En la punta de un cabo rodea el relieve acelerando, con rachas, y luego cae al otro lado. Estas zonas se ven por el color del agua: más oscura donde sopla.",
                  "La niebla se forma cuando aire cálido y húmedo pasa sobre agua más fría: su vapor se condensa en gotitas, como el vaho en un cristal frío. En primavera y a principios de verano es niebla de advección, que llega con el viento y puede durar días. En una noche despejada y en calma es niebla de radiación, que nace sobre la tierra enfriada, en un estuario o un puerto, y se levanta con el sol. Las señales: viento flojo, aire muy húmedo, temperatura del aire casi igual a la del agua, un parte que anuncia bruma o visibilidad reducida. A bordo se actúa antes de dejar de ver. Se encienden las luces de navegación, se ponen los chalecos, se reduce la velocidad, se coloca un vigía a proa que no charla con la tripulación y se emite la señal sonora del velero en marcha: un sonido largo seguido de dos cortos, cada dos minutos. Se anota la posición GPS, se abandonan los canales por donde pasan los buques y, si la visibilidad baja a pocas esloras, se fondea apartado.",
                  "La ola se describe con tres números. La altura: de la cresta al seno. El periodo: los segundos entre dos crestas. La dirección: de dónde viene. El periodo lo cambia todo. Una ola de metro y medio con periodo de 12 segundos es una mar de fondo larga: el barco sube y baja con suavidad. La misma altura con 5 segundos de periodo es un mar corto, que golpea el casco cada cinco segundos, sacude a la tripulación y hace cabecear al barco. A igual altura, la mar de fondo larga lleva además mucha más energía: sobre poco fondo se levanta y rompe con mucha más fuerza. La ola de través hace balancear el barco y una rompiente puede tumbarlo: se cambia de rumbo para tomarla a 45 grados. La ola de popa empuja el barco, que surfea: el timón se endurece y el barco puede atravesarse o dar una trasluchada sin aviso. Se reduce vela, se sujeta el timón con firmeza y se controla la velocidad.",
                  "La borrasca que llega se anuncia por la presión. El barómetro mide la presión del aire en hectopascales, hPa. Una bajada lenta, un hPa por hora, avisa de un viento que se levanta; seis hPa en tres horas, de un temporal cercano. El orden de las señales es casi siempre el mismo. Primero una mar de fondo larga llegada de lejos, antes de cualquier viento. Después nubes blancas finas en lo alto, los cirros, y un cielo velado con un halo alrededor del sol. Luego el cielo se espesa y baja, el barómetro se desploma, llega la lluvia y el viento rola. Entre dos perturbaciones, la ventana meteorológica es el rato de calma que permite volver o doblar un cabo. Se mide de antemano, con el parte. El puerto de refugio se decide antes de salir, con buen tiempo, no bajo la lluvia: se anota, se conoce su entrada, a qué hora de marea se puede tomar y de qué viento está protegido. Cuando llega la mar de fondo larga y el barómetro baja, no se discute: se va.",
                  ],
            "q": "Navega en una bahía. El parte da viento del oeste fuerza 4. En tres horas la presión pasa de 1 018 a 1 012 hPa y llega una mar de fondo larga del suroeste. Su puerto de refugio se abre por un paso orientado al oeste y la marea está vaciando. ¿Qué hace y por qué?",
            "a": "Seis hPa en tres horas: un temporal está cerca, y la mar de fondo larga que precede al viento lo confirma. Se vuelve de inmediato, antes de que el viento levante el mar. El paso mira al oeste y la vaciante sale contra la mar: es el peor momento, un mar empinado que rompe. Se calcula pues la llegada para la estoa o el inicio de la creciente; si no es posible, se elige otro refugio, abrigado del oeste, decidido de antemano.",
        },
        "meteo-regate": {
            "t": "La meteorología de regata",
            "p": ["El viento del agua no es el del modelo. El modelo es un cálculo informático sobre una cuadrícula de varios kilómetros: da una media, no el viento bajo su proa. En el agua se lee el campo de regata. Tres fuentes se cruzan. El catavientos, una cinta pequeña en lo alto del mástil, muestra de dónde viene el viento en ese instante. La racha es una zona de viento más fuerte: se ve como una mancha oscura en el agua, donde la superficie está más rizada, mientras que el agua clara y lisa anuncia poco viento. Y los demás barcos: una vela que escora de golpe, un rival que acelera a lo lejos, son información gratis. Antes de la primera señal se hacen bordos de prueba y se anota el rumbo de ceñida de cada bordo con el compás. Es su medida del día, mucho más fiable que cualquier página web.",
                  "El viento nunca sopla recto como una regla: gira. Una oscilación es un vaivén regular alrededor de una dirección media, por ejemplo diez grados a la derecha y luego diez a la izquierda, cada cinco a diez minutos. Una rotación persistente es un cambio duradero: el viento gira y no vuelve. No es lo mismo y no se juega igual. Con una oscilación se vira cuando el viento le hace perder: está desfavorecido en un bordo y el otro pasa a ser mejor. Con una rotación persistente se va hacia el lado de donde gira el viento, porque allí llegará primero. El lado favorecido es el que se acerca más a la baliza de barlovento. Imagine una escalera: cada vez que toma el bordo correcto, sube un peldaño más que los demás. Elegir un bordo es ganar esos peldaños, y perderlos si se equivoca.",
                  "La costa, los árboles y los edificios tuercen el viento. La sombra de viento es la zona a sotavento de un obstáculo, donde el viento es débil y desordenado, hasta una distancia de diez veces la altura del obstáculo. Un acantilado, una fila de álamos, un cobertizo o el casco de un buque: se evita pasar por detrás. Al contrario, el viento se acelera cuando se canaliza: entre dos islas, a lo largo de un valle, al final de un dique, como el agua en una manguera que se aprieta. El efecto de orilla es un cambio de viento cerca de la costa, por el calentamiento de la tierra y por el rozamiento, que frena el aire en la superficie. El viento suele girar allí unos veinte grados. Por último, el rechazo de la costa es el viento que se esfuma al acercarse demasiado: uno queda atrapado y ve pasar a los demás. Se estudia el relieve en la carta la víspera y se confirma en el agua durante el calentamiento.",
                  "El pronóstico de la víspera por la noche prepara la jornada. Se elige una fuente de confianza, a menudo el boletín del servicio meteorológico oficial, y un modelo de malla fina, que divide la región en cuadrados de pocos kilómetros, en lugar del modelo mundial. Se relee tres veces: la víspera hacia las ocho, por la mañana al despertar y una última vez una hora antes de botar. Si las tres lecturas coinciden, el pronóstico es fiable; si se contradicen, se guardan dos escenarios. En el briefing de la mañana se conservan cinco cosas: dirección del viento, fuerza media y rachas, hora del cambio, marea y hora en que pueden llegar un chubasco o una tormenta. Lo demás es ruido. Se anotan estas cinco líneas en el cuaderno, siempre igual, para poder compararlas luego con la realidad.",
                  "El cielo es un instrumento gratuito. El cúmulo es la nube blanca de contornos nítidos, con forma de coliflor: nace del aire cálido que sube, y el viento que baja por debajo suele ser más fuerte que el del día anterior. Bajo un cúmulo hay una racha, que se ve llegar como la mancha oscura en el agua. Los cúmulos alineados en calles indican un viento bien establecido en su dirección. Un rollo es una nube larga en forma de cilindro bajo un frente de chubasco: es la señal de que llega un golpe de viento. El chubasco, la nube oscura que arrastra una cortina de lluvia, trae viento más fuerte, con un cambio brusco en los minutos previos a la lluvia. Una nube que crece hacia arriba a ojos vistas anuncia tormenta: no se discute, se vuelve a puerto. Se mira el cielo cada diez minutos, como se mira el compás.",
                  "El día de la regata se decide con una parrilla escrita antes de la salida. Nada de decisiones en caliente, cuando se está cansado y la salida se acerca. La parrilla cabe en cuatro líneas. Plan A: el lado del recorrido que se quiere jugar, con la razón. Plan B: lo que se hace si el plan A es erróneo. La señal que hace cambiar de opinión: un hecho preciso y medible, por ejemplo «si el viento gira más de quince grados a la izquierda durante diez minutos, pasamos al plan B». Y el límite de seguridad: la fuerza del viento a partir de la cual se vuelve a puerto. Tras la regata se rellena el cuaderno meteorológico: lo previsto, lo ocurrido, el plan jugado y lo que se haría de otro modo. Una regata sin cuaderno no enseña nada; con veinte cuadernos se conoce el campo mejor que cualquier modelo."],
            "q": "Está en la línea de salida. El viento oscila diez grados alrededor de 230°, cada siete minutos. Acaba de pasar a 240°, y el viento medio de la mañana era 230°. ¿Qué es lo primero que hace y cuándo decide cambiar de plan?",
            "a": "Se compara con la media: 240° son diez grados a la derecha, es decir el final de una oscilación, no una rotación. No se abandona el plan A por eso. La señal que hace cambiar de opinión está fijada de antemano: si el viento se queda en 240° más de diez minutos sin volver hacia 230°, ya no es una oscilación sino una rotación persistente, y se pasa al plan B yendo hacia el lado de donde gira el viento.",
        },
        "balisage": {
            "t": "Balizamiento y luces",
            "p": ["El balizamiento guía y advierte de peligros. En Europa se sigue el sistema AISM/IALA, región A. Las marcas laterales bordean un canal; se describen en el sentido convencional, al entrar en un puerto desde la mar.",
                  "Marca de babor: roja, cilíndrica (se deja a babor). Marca de estribor: verde, cónica (se deja a estribor). Al entrar se ve rojo a la izquierda y verde a la derecha; al salir, al revés.",
                  "Una marca cardinal lleva el nombre del lado donde está el agua segura: una cardinal Norte se pasa al norte de ella. Norte: negra arriba, amarilla abajo; Sur: amarilla arriba, negra abajo; Este: negro-amarillo-negro; Oeste: amarillo-negro-amarillo.",
                  "Una {bouee|boya} negra con bandas rojas marca un peligro aislado (se evita ampliamente); una boya de franjas verticales rojas y blancas, aguas navegables; una marca amarilla, una zona especial.",
                  "De noche, un velero a vela lleva una luz roja a babor, una verde a estribor y una blanca a popa; si mide menos de 20 metros, puede reunirlas en un solo farol tricolor en el tope del mástil. En cuanto avanza a motor, incluso con las velas izadas, lleva las luces de un buque de propulsión mecánica: con el tricolor apagado, muestra las luces de costado, la luz de alcance y una «luz de tope», una luz blanca dirigida hacia proa (sector de 225°) que no está necesariamente en lo más alto del mástil. Con menos de 12 metros, una luz blanca todo horizonte puede sustituir a la luz de tope y a la de alcance; las luces de costado siguen encendidas."],
            "q": "Entras en puerto desde la mar y ves una boya roja cilíndrica. ¿Por qué lado la dejas?",
            "a": "Por babor (rojo a la izquierda al entrar).",
        },
        "abordage": {
            "t": "Evitar el abordaje en el mar (COLREG)",
            "p": ["El COLREG es el reglamento internacional de 1972 para prevenir los abordajes en el mar (RIPA en español). Se aplica a todos los buques, veleros incluidos; durante una regata, las reglas de regata rigen entre los competidores (capítulos 9 a 11).",
                  "Tres deberes preceden a toda regla de paso: vigilar (regla 5), reconocer el riesgo de abordaje — si la demora de un buque que se aproxima no cambia, el riesgo existe (regla 7) — y actuar pronto y con decisión (regla 8).",
                  "Recuerda dos papeles: el buque que debe apartarse maniobra pronto y con decisión; el otro mantiene rumbo y velocidad mientras el primero actúa.",
                  "En resumen, a vela: viento por bandas distintas, se aparta el que lo recibe por babor; por la misma banda, el de barlovento; el que alcanza se aparta; un barco a motor se aparta de un velero."],
            "q": "Dos veleros se cruzan en el mar, fuera de regata. El primero recibe el viento por estribor, el segundo por babor. ¿Cuál se aparta y según qué regla?",
            "a": "El que recibe el viento por babor se aparta (COLREG 12 a) i)).",
        },
        "depart": {
            "t": "Regata: la salida y el recorrido",
            "p": ["Una regata la organiza el {comite-de-course|comité de regata}, que desde su {bateau-comite|barco del comité} coloca la {ligne-de-depart|línea de salida}: el espacio entre el barco del comité y una {marque-de-depart|baliza de salida}. Antes de la {signal-de-depart|señal de salida} se permanece en el lado de pre-salida de la línea.",
                  "Si en la señal alguna parte del casco de un barco está en el lado del recorrido de la línea, es una {faux-depart|salida anticipada}: debe volver y salir de nuevo. Si el comité no puede identificar a los barcos, puede señalar una {rappel-general|llamada general}. Atención: con la bandera U o la bandera negra (RRS 30.3 y 30.4) no hay llamada individual; un barco identificado con alguna parte del casco, durante el último minuto, en el triángulo formado por los extremos de la línea y la primera baliza queda descalificado sin audiencia, y volver no cambia nada. Si la salida se repite, esa descalificación se anula con la bandera U, pero no con la bandera negra.",
                  "El {parcours|recorrido}, descrito en las instrucciones de regata, suele ser: salida, ceñida hasta la {bouee-au-vent|baliza de barlovento}, descenso hacia la {bouee-sous-le-vent|baliza de sotavento} o una {porte|puerta}, a veces varias vueltas, y {arrivee|llegada} en la {ligne-d-arrivee|línea de llegada}."],
            "q": "En tu salida, el comité iza la bandera X con un sonido. ¿Qué significa para ti y qué haces?",
            "a": "Es una llamada individual (RRS 29): al menos un barco debe volver, no necesariamente el tuyo. Te afecta si en la señal parte de tu casco estaba en el lado del recorrido, o si todavía debes cumplir la regla 30.1 (bandera I). En ese caso vuelves hasta tener todo el casco en el lado de pre-salida (pasando por una prolongación de la línea si se aplica la regla 30.1) y luego cruzas la línea; hasta entonces no has salido.",
        },
        "priorites": {
            "t": "Regata: las prioridades",
            "p": ["En regata, la parte 2 de las {regles-de-course|reglas de regata} dice quién debe mantenerse separado de quién. Bastan dos nociones: la amura (capítulo 2) y el solape. Un barco está «por la popa» de otro cuando su casco queda enteramente detrás de una línea perpendicular al eje del otro que pasa por su punto más a popa; si no, los barcos tienen solape.",
                  "Se leen las reglas en orden: amuras opuestas (10); misma amura, con solape (11) o sin solape (12). La virada (13) va primero. Las reglas 14 a 17 limitan los derechos de las reglas 10 a 13.",
                  "Un barco con {priorite|derecho de paso} puede mantener su rumbo, pero no debe cambiarlo sin dejar al otro espacio para mantenerse separado. Si se cree que se ha infringido una regla, se puede señalar: es la {protestation|protesta}."],
            "q": "A va en amura de estribor, B en amura de babor; sus rumbos convergen. B ve que A no cambia de rumbo. ¿Quién se mantiene separado, según qué regla? ¿Qué debe hacer A si ve que B no se aparta?",
            "a": "B se mantiene separado (RRS 10). A, aunque tenga derecho de paso, debe evitar el contacto en cuanto sea claro que B no se aparta (RRS 14).",
        },
        "marques": {
            "t": "Regata: balizas, obstáculos y penalizaciones",
            "p": ["En las balizas el juego se estrecha. La zona es el círculo de tres esloras alrededor de la baliza. Cuando dos barcos deben dejar la baliza por el mismo lado y uno está en la zona, se aplica la regla 18.",
                  "El espacio en la baliza es el espacio para navegar hasta la baliza y luego rodearla por el lado requerido. Los obstáculos (una roca, un barco fondeado…) tienen sus propias reglas (19 y 20).",
                  "Un barco que cree haber infringido una regla puede exonerarse en el agua, sin esperar: hace una {penalite|penalización} de dos {tour-de-penalite|giros} (uno solo para la regla 31). Si no, el otro barco puede protestar y un {jury|jurado} decide tras la regata.",
                  "Sea cual sea la regla, prima la deportividad: no se gana haciendo trampa."],
            "q": "Dos barcos con solape llegan a una baliza que se deja a babor; A está por dentro, B por fuera, y uno está en la zona. ¿Quién debe dar espacio en la baliza?",
            "a": "B, el barco exterior, da a A, el interior, espacio en la baliza (RRS 18).",
        },
        "securite": {
            "t": "Seguridad en el mar",
            "p": ["Antes de salir: leer el {bulletin-meteo|parte meteorológico}, revisar el material, decir a alguien la hora prevista de regreso. A bordo, cada persona tiene un chaleco salvavidas adecuado, que se lleva puesto cuando las condiciones lo exigen.",
                  "Tres niveles de llamada por VHF, en el canal 16 (escucha de socorro): MAYDAY (dicho tres veces) para un peligro grave e inminente; PAN PAN para una urgencia sin peligro inmediato; SÉCURITÉ para un aviso de navegación o meteorológico.",
                  "En Francia, el socorro en el mar lo coordinan los CROSS, localizables en el canal 16 o, desde un móvil, en el 196.",
                  "{homme-a-la-mer|Hombre al agua}: gritar «hombre al agua», lanzarle un aro salvavidas, designar a una persona que no lo pierda nunca de vista y dar la alarma. Hay varios métodos de recuperación: aprende uno en la práctica, con un monitor."],
            "q": "¿Cuándo se usa MAYDAY y cuándo PAN PAN?",
            "a": "MAYDAY: peligro grave e inminente para una persona o el barco. PAN PAN: urgencia sin peligro inmediato, por ejemplo una avería que se controla.",
        },
    },
    "revision": [
        ("Navegas al 270° (oeste) con viento del norte. ¿Qué rumbo y qué amura?", "El norte está a tu derecha: el viento llega por estribor, perpendicular — es el través, amura de estribor."),
        ("La amplitud de marea es de 8 m. ¿Cuánto sube el agua durante la tercera hora del flujo?", "3/12 de 8 m = 2 m."),
        ("Dos veleros van en la misma amura; A está a barlovento de B. ¿Quién se aparta, en el mar fuera de regata y luego en regata?", "A, en ambos casos: COLREG 12 a) ii) en el mar, RRS 11 en regata (barcos con solape)."),
        ("¿Qué marca lateral se deja a estribor al entrar en puerto? ¿Y qué se dice por VHF ante un peligro grave e inminente?", "La verde, cónica. «MAYDAY», tres veces, en el canal 16."),
    ],
}

TEXTES["pt"] = {
    "titre": "Curso teórico de vela",
    "desc": "Um curso teórico de vela gratuito em {n} capítulos: vocabulário, andamentos, rumo, marés, meteorologia, balizagem, COLREG e regras de regata (RRS 2025-2028), com exercícios corrigidos.",
    "h1": "Curso teórico de vela",
    "intro": "Um curso completo e gratuito, do vocabulário do barco às noções básicas de uma carta costeira, em {n} capítulos. Cada capítulo só pressupõe os anteriores: leia-os por ordem. Cada regra é citada com o seu número e título exatos, com o que obriga; cada capítulo termina com um exercício corrigido, e o curso com quatro perguntas de revisão. Não é pedida nenhuma inscrição.",
    "sommaire": "Índice — {n} capítulos", "chap": "Capítulo", "regles": "Regras citadas", "exo": "Exercício", "corr": "Correção",
    "haut": "↑ Índice", "rev": "Revisão do curso", "rev_intro": "Quatro perguntas que retomam todo o curso.", "schema": "Esquemas",
    "note": "Fontes: Racing Rules of Sailing 2025-2028 (World Sailing, {lien}); COLREG 1972 (OMI), com os títulos do texto inglês oficial; balizagem AISM/IALA, região A. Estes resumos não substituem os textos, que prevalecem; os casos particulares não são tratados e o curso não substitui nem uma formação prática nem o exame.",
    "regles_texte": {
        "rrs:10": "Quando dois barcos estão em amuras opostas, o barco com amura a bombordo mantém-se afastado do barco com amura a estibordo.",
        "rrs:11": "Quando dois barcos estão na mesma amura e sobrepostos, o barco de barlavento mantém-se afastado do de sotavento.",
        "rrs:12": "Quando dois barcos estão na mesma amura e sem sobreposição, o barco que está atrás mantém-se afastado do que está à frente.",
        "rrs:13": "Depois de passar com a proa ao vento, um barco mantém-se afastado dos outros até estar de bolina; durante esse tempo não lhe são aplicáveis as regras 10, 11 e 12.",
        "rrs:14": "Um barco evita o contacto com outro se for razoavelmente possível; mesmo com prioridade, deve agir logo que seja claro que o outro não se afasta.",
        "rrs:15": "Quando um barco adquire prioridade, deixa primeiro ao outro espaço para se afastar, salvo se a adquirir por ação do outro.",
        "rrs:16": "Quando um barco com prioridade muda de rumo, deixa ao outro espaço para se afastar.",
        "rrs:17": "Se um barco que estava atrás fica sobreposto a menos de dois comprimentos de casco a sotavento de um barco na mesma amura, não deve navegar acima do seu rumo próprio, salvo se passar prontamente por trás do outro.",
        "rrs:18": "Quando os barcos devem deixar uma marca do mesmo lado e um deles está na zona (três comprimentos de casco), o barco exterior, se estão sobrepostos, dá espaço na marca ao interior.",
        "rrs:19": "Quando barcos sobrepostos passam um obstáculo, o barco exterior dá ao interior espaço para passar entre si e o obstáculo.",
        "rrs:20": "Um barco que se aproxima de um obstáculo pode chamar para ter espaço para virar; o barco chamado vira logo ou responde «Vira», e depois deixa esse espaço.",
        "rrs:44": "Um barco que possa ter infringido uma regra da parte 2 ou a regra 31 pode exonerar-se fazendo prontamente uma penalização de duas voltas (cada volta inclui uma viragem e uma cambada) depois de se afastar dos outros; basta uma volta para a regra 31; se causou dano grave ou obteve vantagem significativa, a penalização é a desistência.",
        "rrs:2": "Os barcos e os seus proprietários competem segundo os princípios reconhecidos de desportivismo e jogo limpo; um barco só é penalizado por esta regra se ficar claramente estabelecido que os infringiu.",
        "rrs:1": "Um barco ou concorrente presta toda a ajuda possível a qualquer pessoa ou embarcação em perigo.",
        "rrs:26": "A partida segue uma sequência de sinais: atenção cinco minutos antes do sinal de partida (salvo outro intervalo fixado pelo anúncio de regata ou pelas instruções de regata), preparação quatro minutos antes, retirada da bandeira de preparação um minuto antes, partida a zero; valem os sinais visuais, não o som.",
        "rrs:29": "Se no seu sinal de partida alguma parte do casco de um barco está do lado do percurso da linha, ou se um barco tem de cumprir a regra 30.1, a comissão iça a bandeira X com um sinal sonoro (chamada individual), salvo quando se aplica a regra 30.3 ou 30.4. Se não consegue identificar os barcos em falta ou houve um erro no procedimento, pode sinalizar uma chamada geral (Primeiro Substituto com dois sinais sonoros).",
        "rrs:30": "Quando a bandeira I foi içada, um barco com alguma parte do casco do lado do percurso da linha de partida ou de um dos seus prolongamentos no último minuto antes do seu sinal de partida deve, antes de partir, passar por um prolongamento da linha até ter todo o casco do lado de pré-partida (regra 30.1).",
        "rrs:28": "Um barco parte, navega o percurso descrito nas instruções de regata e termina.",
        "rrs:31": "Durante a regata, um barco não toca numa marca de partida antes de partir, numa marca que inicia, delimita ou termina o troço que navega, nem numa marca de chegada depois de terminar.",
        "col:5": "Qualquer embarcação mantém em permanência uma vigilância adequada, visual e auditiva, por todos os meios disponíveis.",
        "col:7": "Uma embarcação usa todos os meios disponíveis para determinar se existe risco de abalroamento; em caso de dúvida considera-se que existe, nomeadamente se a marcação de uma embarcação que se aproxima não varia sensivelmente.",
        "col:8": "Uma manobra para evitar o abalroamento é franca, feita com ampla antecedência e suficientemente grande para ser vista pela outra embarcação; evita-se uma série de pequenas alterações.",
        "col:12": "Dois veleiros: se cada um recebe o vento por um bordo diferente, o que o recebe por bombordo afasta-se da rota do outro; se ambos o recebem pelo mesmo bordo, o de barlavento afasta-se do de sotavento.",
        "col:13": "Qualquer embarcação que alcance outra afasta-se da rota desta; alcança a que chega de mais de 22,5° por ante-a-ré do través da outra.",
        "col:14": "Duas embarcações de propulsão mecânica que se encontram de proa cada uma altera o rumo para estibordo e cruzam-se por bombordo.",
        "col:15": "Duas embarcações de propulsão mecânica com rotas que se cruzam: a que vê a outra por estibordo afasta-se e, se possível, evita passar-lhe pela proa.",
        "col:16": "A embarcação que deve afastar-se age o mais cedo possível e com decisão para passar bem afastada.",
        "col:17": "A embarcação que não tem de se afastar mantém rumo e velocidade; pode manobrar logo que seja evidente que a outra não se afasta, e deve fazê-lo se o abalroamento já não puder ser evitado só pela manobra da outra.",
        "col:18": "Uma embarcação de propulsão mecânica em marcha afasta-se da rota de uma embarcação à vela (e de uma embarcação sem governo, com capacidade de manobra restrita ou que pesca).",
        "col:25": "Uma embarcação à vela em marcha mostra luzes de bordo (vermelha a bombordo, verde a estibordo) e uma luz de popa branca.",
    },
    "ch": {
        "vocabulaire": {
            "t": "O barco e o seu vocabulário",
            "p": ["Um veleiro descreve-se pelas suas partes. O {coque|casco} é o corpo do barco; a {etrave|proa} é a frente, a {etambot|popa} a traseira. O {pont|convés} cobre-o, e o {cockpit|cockpit} é onde se senta para governar.",
                  "Olhando para a proa, {babord|bombordo} fica à esquerda (luz vermelha, de noite) e {tribord|estibordo} à direita (luz verde).",
                  "O {mat|mastro} leva as velas: a {grand-voile|grande}, presa ao mastro e à {bome|retranca}, e à frente o {foc|estai} ou a {genois|genoa}. Içam-se com as {drisse|adriças} e regulam-se com as {ecoute|escotas}. A bordo, uma corda chama-se {bout|cabo}.",
                  "Debaixo de água, a {quille|quilha} limita o abatimento e o seu {lest|lastro} endireita o barco; o {safran|leme}, comandado pela {barre|cana}, dirige-o."],
            "q": "Está ao leme a olhar para a proa. De que lado fica estibordo, e que cor de luz leva à noite?",
            "a": "À direita; a luz de estibordo é verde (bombordo, à esquerda, leva a luz vermelha).",
        },
        "vent": {
            "t": "O vento e os andamentos",
            "p": ["O vento nomeia-se pelo ponto de onde vem: um vento de norte sopra para sul. O lado de onde vem diz-se {au-vent|barlavento}; o lado oposto, {sous-le-vent|sotavento}.",
                  "Um veleiro não pode avançar contra o vento: de cada lado dessa direção, cerca de 45 graus, estende-se a {zone-de-non-vent|zona sem vento}. Avança em todas as outras direções, chamadas {allure|andamentos}.",
                  "Do mais próximo do vento ao mais afastado: a {pres|bolina} (cerca de 45° do vento), a {bon-plein|bolina folgada}, o {travers|través} (90°), o {largue|largo} (cerca de 120° a 135°) e a {vent-arriere|popa} (180°).",
                  "A amura diz por que lado chega o vento: {tribord-amures|amura a estibordo} se chega pela direita do barco, {babord-amures|amura a bombordo} pela esquerda.",
                  "A bordo sente-se o {vent-apparent|vento aparente}, soma do {vent-reel|vento real} e do vento criado pelo avanço do barco; parece vir mais de proa do que o real."],
            "q": "O vento chega pela direita, perpendicular ao eixo do barco. Que andamento, que amura?",
            "a": "O través, amura a estibordo (o vento chega por estibordo).",
        },
        "manoeuvres": {
            "t": "Regular as velas e manobrar",
            "p": ["As velas regulam-se conforme o andamento: {border|caça-se} (puxa-se a escota) para ir para o vento, {choquer|folga-se} (larga-se) para se afastar. Uma vela que {faseyer|bate} está demasiado folgada.",
                  "Para mudar de direção: {lofer|orçar} é aproximar-se do vento; {abattre|arribar} é afastar-se.",
                  "{virer|Virar} é fazer passar a proa pelo vento; avisa-se a tripulação com «{pare-a-virer|pronto a virar}». {empanner|Cambar} é fazer passar a popa pelo vento: a retranca atravessa o barco, o que é perigoso; anuncia-se «{pare-a-empanner|pronto a cambar}» e respeita-se o aviso {attention-a-la-bome|cuidado com a retranca}.",
                  "Quando o vento aumenta, o barco {gite|adorna} mais: folgam-se as escotas, orça-se suavemente, ou {prendre-un-ris|tira-se um rizo}, isto é, reduz-se a superfície da grande."],
            "q": "O vento aumenta e o barco adorna demais. Indique dois gestos para o aliviar.",
            "a": "Folgar as escotas (sobretudo a da grande) e tirar um rizo; também se pode orçar um pouco para que as velas trabalhem menos.",
        },
        "cap": {
            "t": "Rumo, distância e carta",
            "p": ["O {cap|rumo} é a direção do barco, em graus de 0 a 360 a partir do norte: 090° é este, 180° sul, 270° oeste.",
                  "O {noeud-vitesse|nó} é a unidade de velocidade: uma milha náutica por hora. Uma milha vale 1 852 metros, um minuto de latitude, que se lê na escala vertical da carta. Distância = velocidade × tempo.",
                  "A agulha dá o rumo da agulha. Corrigido do desvio (próprio do barco) dá o rumo magnético; corrigido da declinação (diferença entre norte magnético e norte verdadeiro, indicada na carta) dá o rumo verdadeiro, a direção do eixo do barco em relação ao norte verdadeiro. Para chegar a um ponto, traça-se na carta a rota a seguir no fundo; dela se deduz o rumo verdadeiro a manter, tendo em conta a corrente e o abatimento. Uma declinação oeste conta-se negativa: verdadeiro = magnético + declinação.",
                  "O vento empurra o barco de lado e afasta-o da direção para onde aponta: é o {derive|abatimento}, a deriva devida ao vento; o percurso seguido em relação à água chama-se rota na superfície. A corrente, por sua vez, desloca a massa de água, e o barco com ela. Combinando a rota na superfície e a corrente, cada uma com a sua direção e velocidade, obtém-se a {route-fond|derrota no fundo}, a rota realmente seguida sobre o fundo, que pode ser diferente do rumo."],
            "q": "Navega a 6 nós. Em quanto tempo percorre 15 milhas?",
            "a": "15 ÷ 6 = 2,5 horas, isto é, 2 h 30.",
        },
        "marees": {
            "t": "Marés e correntes",
            "p": ["A {maree|maré} é a subida e a descida do mar, cerca de duas vezes por dia. O mar sobe durante a {flot|enchente} até à {pleine-mer|preia-mar}, depois desce durante a {jusant|vazante} até à {basse-mer|baixa-mar}. Passam cerca de seis horas entre preia-mar e baixa-mar.",
                  "A {marnage|amplitude da maré} é a diferença de altura entre preia-mar e baixa-mar. Na {etale|estofa}, no momento da inversão, quase não há {courant|corrente} de maré.",
                  "A regra dos duodécimos estima a altura durante a maré: da amplitude, a água sobe 1/12 na primeira hora, 2/12 na segunda, 3/12 na terceira, 3/12 na quarta, 2/12 na quinta, 1/12 na sexta.",
                  "A corrente de maré leva o barco: favorável, ajuda; contrária, trava. Quando a corrente vai contra o vento, o mar fica mais curto e encapelado."],
            "q": "A amplitude é de 6 m. Quanto subiu a água após duas horas de enchente?",
            "a": "1/12 + 2/12 = 3/12, isto é, 1/4 de 6 m: 1,5 m.",
        },
        "meteo": {
            "t": "A meteorologia",
            "p": ["A escala de {beaufort|Beaufort} classifica o vento de 0 a 12: força 4 = 11 a 16 nós, força 6 = 22 a 27 nós, força 8 = 34 a 40 nós (temporal). Acima da força 6, navegar exige experiência.",
                  "Um {anticyclone|anticiclone} é uma zona de altas pressões (acima de cerca de 1 013 hPa): tempo estável, vento fraco. Uma {depression|depressão} é uma zona de baixas pressões: nuvens, chuva, vento mais forte. No hemisfério norte, o vento gira no sentido horário à volta de um anticiclone e no sentido anti-horário à volta de uma depressão.",
                  "Antes de partir lê-se o {bulletin-meteo|boletim meteorológico}: vento médio, {rafale|rajadas}, estado do mar. Um {grain|aguaceiro} é uma rajada breve com chuva; a {orage|trovoada} obriga a regressar.",
                  "Perto da costa, no verão, a {brise-de-mer|brisa marítima} sopra à tarde para terra; a {brise-de-terre|brisa terrestre} sopra de noite para o largo. A {houle|ondulação} é uma onda longa vinda de longe; o {clapot|mar picado} é um mar curto e desordenado."],
            "q": "O boletim anuncia «vento de força 6, rajadas a 8». Converta a força 6 em nós e diga o que significa a força 8.",
            "a": "Força 6: 22 a 27 nós. Força 8: 34 a 40 nós, um temporal — a evitar por uma tripulação principiante.",
        },
        "meteo-offshore": {
            "t": "O tempo no alto mar",
            "p": ["No alto mar desaparece tudo o que vos protegia junto à costa: nada de boletim costeiro de três em três horas na VHF (o rádio de bordo de curto alcance), nada de porto onde abrigar antes de o vento rodar. Uma travessia dura de três a dez dias ou mais, e a previsão deixa de ser um serviço que se ouve para se tornar um recurso que se leva a bordo, como a água ou o gasóleo. Antes de largar, enche-se o barco de cartas de vento para dez dias, sabendo já quando serão substituídas por outras novas. Uma previsão envelhece depressa: quanto mais velha, mais mente. A pergunta do navegador muda: já não «que tempo fará amanhã?», mas «de que estou seguro, e até quando?».",
                  "O ficheiro GRIB é o veículo desse recurso: um ficheiro binário muito compacto que contém, para cada ponto de uma grelha posta sobre a carta, o valor previsto do vento, da pressão e por vezes ondas, corrente ou nuvens, para cada passo de tempo (de três em três ou de seis em seis horas). Escolhe-se uma zona, por exemplo vinte graus por vinte, uma resolução, os parâmetros e um horizonte, isto é, até que hora futura chega a previsão. O tamanho depende dessas escolhas: vento e pressão a três dias cabem em algumas dezenas de kilobytes, vento, ondas e corrente a dez dias em algumas centenas. Esse tamanho decide se o ficheiro passa por uma ligação por satélite lenta. Cada modelo atualiza-se por ciclos chamados «runs», quatro vezes por dia os principais: descarrega-se o mais recente e anota-se sempre a hora de emissão, porque um GRIB sem hora não serve de nada.",
                  "Um GRIB é apenas a saída de um modelo, e há vários modelos globais. Cada um corta a atmosfera numa grelha de quadrados, a sua malha: quanto mais pequenos, mais fino o pormenor. O GFS americano (NOAA) tem uma malha de cerca de 25 quilómetros e prevê até dezasseis dias, mas só os primeiros sete ou dez são fiáveis. O IFS do centro europeu ECMWF tem uma malha de cerca de nove quilómetros e fama de aguentar melhor aos dez dias. O ICON alemão (DWD) tem uma malha de treze quilómetros e pára por volta dos sete dias e meio. Os três têm tendências conhecidas: uma malha larga suaviza as rajadas e subestima o vento forte numa passagem estreita, por exemplo junto a um cabo. Sobretudo, quando dois modelos divergem, não é um problema: é uma informação. Como dois amigos que dão caminhos diferentes para o mesmo porto, o desacordo diz que nesse dia a atmosfera é instável, por isso convém guardar margem.",
                  "Os ensembles levam a ideia mais longe: o modelo é lançado de vinte a cinquenta vezes com pequeníssimas variações iniciais, e cada lançamento chama-se membro. Se os membros ficam juntos, a previsão é fiável; se se abrem em leque, não é. Essa dispersão mede a confiança e lê-se num meteograma de ensemble: uma curva por membro, com o feixe a alargar-se com o tempo. Cuidado com a média: se metade dos membros passa a depressão a norte da vossa rota e a outra metade a sul, a média anuncia um vento moderado que ninguém vai viver. É a rota que contorna uma ilha passando pelo meio, sobre as rochas. Até o cenário mediano pode mentir. Lê-se, pois, todo o leque, identifica-se o pior cenário plausível e decide-se se barco e tripulação o aguentam.",
                  "Na carta de pressão é preciso reconhecer o que chega dentro de trinta e seis horas. Uma depressão é um centro de baixa pressão, que se reconhece pelas isóbaras (linhas de igual pressão, em hectopascais) apertadas: quanto mais próximas, mais vento. A frente quente vem primeiro: o barómetro desce, o céu cobre-se de cirros e depois fecha, chega a chuva, e no hemisfério norte o vento roda para a direita. A frente fria segue-se: uma linha de aguaceiros, um vento que muda de repente e reforça, depois céu limpo e pressão a subir. Nos trópicos o quadro muda: os alísios são ventos regulares de nordeste (a norte do equador) ou de sudeste (a sul), de quinze a vinte e cinco nós, que se seguem durante dias. Encontram-se na zona de convergência intertropical, os calmos equatoriais, uma faixa de calmarias e aguaceiros violentos por volta dos 5° norte, que se atravessa onde é mais estreita.",
                  "Receber o tempo sem rede é uma arte à parte. Em HF (onda curta, alcance de milhares de milhas) capta-se de graça o weatherfax, cartas emitidas como imagens por estações como Northwood ou Pinneberg: precisa-se de um recetor, de um descodificador e de paciência, e as cartas são análises, não ficheiros que se possam ampliar. Por satélite Iridium, um telefone ou uma caixa envia e recebe correio comprimido: pede-se um GRIB por email a um servidor automático que responde em poucos minutos, por alguns euros o megabyte e à velocidade de um modem dos anos noventa. O correio por HF é lentíssimo mas funciona em todo o lado. O NAVTEX é um recetor que imprime avisos de segurança e boletins numa frequência fixa, mas o alcance mal passa de duzentas ou trezentas milhas: no alto mar cala-se, e outro serviço por satélite, o SafetyNET, difunde os avisos. O que não funciona: contar com o 4G além de poucas milhas, ou com um só meio. Levam-se duas fontes, testam-se antes de partir e anota-se o que tinham previsto."],
            "q": "O GRIB de ontem anunciava vento de sudoeste de 25 nós daqui a 48 horas. Esta manhã um segundo modelo diz 40 nós à mesma hora. O que fazem?",
            "a": "Não se escolhe um ao acaso nem se faz a média. O desacordo é uma informação: a atmosfera é instável. Verifica-se a hora de emissão dos dois ficheiros, olha-se o ensemble para estimar a dispersão e prepara-se o barco para o cenário mais duro (40 nós): velas rizadas com antecedência, rota afastada da zona, plano de recurso.",
        },
        "meteo-lac": {
            "t": "O tempo no lago",
            "p": [
                "Um lago não tem maré nem ondulação vinda do largo: a onda que se vê é a que o vento fabrica no local, e cai quase logo que ele cai. O plano de água é estreito, muitas vezes quatro ou cinco quilómetros, e relevos de mil metros ladeiam-no a dois quilómetros da margem. Esse relevo é um segundo motor: aquece, arrefece, canaliza o vento ou corta-o. Imagine uma banheira rodeada de muros: a água fica lisa ou agita-se de repente, conforme o que fazem os muros. Por isso a previsão da véspera diz quase nada da tarde. Dá o vento médio de uma região, isto é, o tipo de dia: vento estabelecido, brisa ou trovoada. A hora exata e o lugar preciso leem-se no local, à beira de água.",
                "A brisa é o motor do lago. Uma brisa térmica é um vento nascido de uma diferença de temperatura. De manhã, água e terra estão mais ou menos à mesma temperatura e o lago está liso. Depois o sol aquece as encostas e o vale muito mais depressa do que a água: o ar quente sobe e o ar mais fresco do lago vem ocupar o seu lugar. É o vento de vale, que sobe para os relevos. Levanta-se por volta das onze ou do meio-dia, atinge o máximo entre as três e as quatro da tarde, muitas vezes entre oito e quinze nós, e cai quando o sol desce. À noite o movimento por vezes inverte-se: o ar arrefecido nas encostas volta a descer para a água; no Lemano, o que desce do Jura chama-se joran. É preciso distingui-lo do vento de gradiente, o que o mapa de pressão em grande escala desenha, como a bise, o vento de nordeste que sopra horas a fio sobre todo o lago, de dia e de noite. O vento de gradiente tem uma duração, a brisa tem um horário: quando o primeiro é forte, esmaga a segunda.",
                "As margens torcem o vento. Debaixo de um cabo o ar tem de contornar a ponta e aperta-se, como a água numa mangueira apertada: em algumas centenas de metros o vento ganha por vezes uma força. Atrás de uma margem alta (falésia, floresta, cidade) é o contrário: a sombra de vento é a zona, a sotavento de um obstáculo, onde o vento é enfraquecido e desordenado. Estende-se por dez a quinze vezes a altura do obstáculo, e uma colina de cem metros pode deixar mais de um quilómetro de água morta diante da sua margem. Por fim a rajada de ravina: o ar frio das encostas corre como água no leito de uma ravina e desemboca de repente no lago. Vê-se chegar como uma mancha escura na água, e chega com vinte graus de rotação e mais dez nós. Antes de se aproximar de uma margem, procuram-se na carta os cabos, as ravinas e os vales perpendiculares à margem.",
                "A trovoada do fim da tarde nasce do calor e da humidade acumulados durante o dia. O ar quente sobe muito alto e forma um cumulonimbo, uma nuvem enorme que pode ultrapassar os dez quilómetros de altura. Num lago de montanha chega muitas vezes entre as quatro e as sete da tarde, depois de um dia abafado. Três sinais veem-se cerca de quarenta minutos antes. Um: um cúmulo que cresce para cima como uma torre, com a base escura e o topo achatado em bigorna. Dois: o vento cai, o ar fica pesado, e depois da nuvem chega um vento frio e brutal, por vezes contrário à brisa, antes da chuva. Três: um ribombar distante ou relâmpagos; contam-se os segundos entre o relâmpago e o trovão, três segundos valem um quilómetro. Ao primeiro sinal não se discute: rumo ao porto, velas reduzidas, coletes postos. Tripulação sentada e baixa, longe do mastro e dos brandais. Não se tenta passar à frente da nuvem ao largo, e não se fica a sotavento de uma falésia.",
                "A previsão que serve de verdade combina um modelo e os olhos. O AROME é o modelo da Météo-France com malha de 1,3 quilómetros: divide o país em quadrados de 1,3 quilómetros de lado e recalcula-se várias vezes por dia. Vê os grandes relevos, os vales, o princípio da brisa e o momento em que se forma uma trovoada. Não vê um cabo de trezentos metros, uma ravina, a sombra de vento de uma fila de árvores. Nenhum modelo resolve o vento a quinhentos metros: a essa escala decide o local. Completa-se com as estações, anemómetros à beira de água que dão o vento medido de dez em dez minutos. Olham-se as webcams dos portos, que mostram o estado da água. Telefona-se ao clube ou à capitania, e perguntam-se aos velejadores do sítio, que navegam aqui há vinte anos: sabem o que nenhuma carta diz. Cruzam-se sempre pelo menos três fontes antes de carregar o barco.",
                "Decidir é escolher entre três respostas. Sair: o boletim, as estações e o céu contam a mesma história e não se anuncia trovoada. Encurtar: fica uma dúvida, por exemplo um cúmulo que incha sobre a crista antes do meio-dia; fica-se perto do porto, dão-se bordos curtos e fixa-se a hora de regresso antes de partir, não quando se está cansado. Voltar: o primeiro sinal de trovoada, ou um vento estabelecido acima do limite que se impôs. Resta a hora do olhar. Até à largada olha-se o ecrã: tem vinte a trinta minutos de atraso, mas prepara o dia. Uma vez na água, sobretudo depois das três, decide o céu, não o telemóvel: o céu está em direto. Levanta-se a cabeça de dez em dez minutos, como se olha a bússola.",
            ],
            "q": "São 16:10 num lago de montanha. O boletim anunciava uma brisa térmica de dez nós e um risco de trovoada baixo. O vento cai de repente, o ar fica pesado e um cúmulo sobre a crista subiu como uma torre escura. O que faz, e porquê já?",
            "a": "Volta-se imediatamente. O vento que cai, o ar pesado e o cúmulo que sobe como uma torre são os sinais que precedem a trovoada cerca de quarenta minutos: é o momento de agir, não de esperar pelo trovão. Reduz-se a vela, põem-se os coletes, senta-se a tripulação baixa e longe do mastro, e faz-se rumo ao porto. O boletim indicava risco baixo, mas dá uma média regional: o céu, esse, está em direto.",
        },
        "meteo-cotier": {
            "t": "O tempo costeiro",
            "p": ["O boletim costeiro é o texto que o serviço meteorológico publica para a faixa de mar até 20 milhas da costa. Lê-se na internet, ouve-se na VHF (o rádio de bordo) e o NAVTEX, um receptor que imprime os avisos marítimos, recebe-o sem linha telefónica. Para as próximas 24 horas dá o vento médio em força Beaufort, o mar, a visibilidade e a tendência. O que diz: uma média sobre uma zona de dezenas de milhas de costa. O que cala: o vento na sua baía, a hora exata de uma borrasca, o mar sobre um baixio de maré. É como a temperatura média de um país: não diz se faz frio à sua porta. Por isso confronta-se: o boletim da manhã com o da véspera, o céu que se vê, uma segunda fonte, e a VHF durante a saída, que transmite os avisos de temporal assim que saem. Um boletim de força 5 pode esconder força 7 no fundo de um estreito.",
                  "A corrente de maré é o rio de água que a maré empurra ao longo da costa. Quando vai no mesmo sentido do vento, o mar alonga-se e achata-se. Quando vai contra o vento, trava o pé de cada onda, que se levanta: o mar fica curto e íngreme, e o mar picado, um mar curto e desordenado, pode partir um barco que o ataque depressa demais. Imagine um tapete rolante que vem na sua direção: quanto mais depressa anda, mais bruscos são os seus passos. A passagem, um canal estreito entre duas ilhas ou dois bancos, e a barra, um fundo de areia ou rocha pouco profundo diante da entrada de um porto, são os piores sítios: a água concentra-se aí e a ondulação levanta-se e rebenta, sobretudo na vazante, quando a corrente sai contra a ondulação que entra. Passa-se na estofa, o momento em que a corrente pára, ou com corrente favorável, nunca contra vento e ondulação ao mesmo tempo.",
                  "A costa fabrica o seu próprio vento. A brisa marítima nasce de uma diferença de calor: de tarde a terra aquece, o ar quente sobe e o ar fresco do mar vem substituí-lo, por vezes a 10 ou 15 nós. Levanta-se por volta do meio-dia e cai ao fim do dia. De noite a terra arrefece mais depressa do que a água e o movimento inverte-se: é a brisa terrestre, mais fraca. Atrás de uma falésia ou de uma costa alta, a sombra de vento, a zona em que o relevo corta o vento, deixa uma calma enganadora e remoinhos numa distância de várias vezes a altura do obstáculo. Entre dois cabos, ou num estreito, o vento comprime-se como a água numa mangueira apertada e ganha muitas vezes uma força. Na ponta de um cabo contorna o relevo acelerando, em rajadas, e depois cai do outro lado. Estas zonas veem-se pela cor da água: mais escura onde sopra.",
                  "O nevoeiro forma-se quando ar quente e húmido passa sobre água mais fria: o vapor condensa-se em gotículas, como o embaciado num vidro frio. Na primavera e no início do verão é nevoeiro de advecção, que chega com o vento e pode durar dias. Numa noite limpa e calma é nevoeiro de radiação, que nasce sobre a terra arrefecida, num estuário ou num porto, e levanta com o sol. Os sinais: vento fraco, ar muito húmido, temperatura do ar quase igual à da água, um boletim que anuncia neblina ou visibilidade reduzida. A bordo age-se antes de deixar de ver. Acendem-se as luzes de navegação, vestem-se os coletes, reduz-se a velocidade, põe-se uma vigia à proa que não conversa com a tripulação e emite-se o sinal sonoro do veleiro em marcha: um som longo seguido de dois curtos, de dois em dois minutos. Anota-se a posição GPS, saem-se dos canais por onde passam os navios e, se a visibilidade desce a poucos comprimentos de barco, fundeia-se fora do caminho.",
                  "A onda descreve-se com três números. A altura: da crista à cava. O período: os segundos entre duas cristas. A direção: de onde vem. O período muda tudo. Uma onda de metro e meio com período de 12 segundos é uma ondulação longa: o barco sobe e desce com suavidade. A mesma altura com 5 segundos de período é um mar curto, que bate no casco de cinco em cinco segundos, sacode a tripulação e faz o barco arfar. A igual altura, a ondulação longa leva também muito mais energia: sobre pouco fundo levanta-se e rebenta com muito mais força. A onda de través faz o barco balançar e uma rebentação pode deitá-lo: muda-se de rumo para a apanhar a 45 graus. A onda de popa empurra o barco, que surfa: o leme endurece e o barco pode atravessar-se ou rondar sem aviso. Reduz-se a vela, segura-se o leme com firmeza e controla-se a velocidade.",
                  "A depressão que chega anuncia-se pela pressão. O barómetro mede a pressão do ar em hectopascais, hPa. Uma descida lenta, um hPa por hora, avisa de um vento que se levanta; seis hPa em três horas, de um temporal próximo. A ordem dos sinais é quase sempre a mesma. Primeiro uma ondulação longa vinda de longe, antes de qualquer vento. Depois nuvens brancas finas no alto, os cirros, e um céu velado com um halo em volta do sol. Depois o céu espessa-se e baixa, o barómetro afunda-se, chega a chuva e o vento roda. Entre duas perturbações, a janela meteorológica é o período de calma que permite regressar ou dobrar um cabo. Mede-se de antemão, com o boletim. O porto de abrigo decide-se antes de sair, com bom tempo, não debaixo de chuva: anota-se, conhece-se a sua entrada, a que hora de maré se pode tomar e de que vento está protegido. Quando chega a ondulação longa e o barómetro desce, não se discute: vai-se.",
                  ],
            "q": "Navega numa baía. O boletim dá vento de oeste força 4. Em três horas a pressão passa de 1 018 para 1 012 hPa e chega uma ondulação longa de sudoeste. O seu porto de abrigo abre-se por uma passagem virada a oeste e a maré está a vazar. O que faz e porquê?",
            "a": "Seis hPa em três horas: um temporal está próximo, e a ondulação longa que precede o vento confirma-o. Regressa-se logo, antes de o vento levantar o mar. A passagem está virada a oeste e a vazante sai contra a ondulação: é o pior momento, um mar íngreme que rebenta. Calcula-se então a chegada para a estofa ou o início da enchente; se não for possível, escolhe-se outro abrigo, protegido do oeste, decidido de antemão.",
        },
        "meteo-regate": {
            "t": "A meteorologia de regata",
            "p": ["O vento da água não é o do modelo. O modelo é um cálculo de computador sobre uma grelha de vários quilómetros: dá uma média, não o vento debaixo da proa. Na água lê-se o campo de regata. Três fontes cruzam-se. A birutinha, uma pequena fita no topo do mastro, mostra de onde vem o vento nesse instante. A rajada é uma zona de vento mais forte: vê-se como uma mancha escura na água, onde a superfície está mais encrespada, enquanto a água clara e lisa anuncia pouco vento. E os outros barcos: uma vela que adorna de repente, um concorrente que acelera ao longe, são informação grátis. Antes do primeiro sinal fazem-se bordos de ensaio e anota-se o rumo de bolina de cada bordo com a bússola. É a sua medida do dia, muito mais fiável do que qualquer site.",
                  "O vento nunca sopra direito como uma régua: roda. Uma oscilação é um vaivém regular em torno de uma direção média, por exemplo dez graus para a direita e depois dez para a esquerda, a cada cinco a dez minutos. Uma rotação persistente é uma mudança duradoura: o vento roda e não volta. Não é a mesma coisa e não se joga da mesma maneira. Com uma oscilação vira-se quando o vento o faz perder: está desfavorecido num bordo e o outro passa a ser melhor. Com uma rotação persistente vai-se para o lado de onde o vento roda, porque é lá que chegará primeiro. O lado favorecido é o que mais se aproxima da bóia de barlavento. Imagine uma escada: cada vez que toma o bordo certo, sobe um degrau a mais do que os outros. Escolher um bordo é ganhar esses degraus, e perdê-los se se enganar.",
                  "A costa, as árvores e os edifícios torcem o vento. A sombra de vento é a zona a sotavento de um obstáculo, onde o vento é fraco e desordenado, até uma distância de dez vezes a altura do obstáculo. Uma falésia, uma fila de choupos, um armazém ou o casco de um navio: evita-se passar atrás. Pelo contrário, o vento acelera quando é canalizado: entre duas ilhas, ao longo de um vale, no fim de um molhe, como a água numa mangueira apertada. O efeito de margem é uma mudança de vento perto da costa, devida ao aquecimento da terra e ao atrito, que trava o ar junto ao solo. O vento aí roda muitas vezes uns vinte graus. Por fim, a recusa da costa é o vento que desaparece quando se chega demasiado perto: fica-se preso e vêem-se os outros passar. Estuda-se o relevo na carta na véspera e confirma-se na água durante o aquecimento.",
                  "A previsão da véspera à noite prepara o dia. Escolhe-se uma fonte de confiança, muitas vezes o boletim do serviço meteorológico oficial, e um modelo de malha fina, que divide a região em quadrados de poucos quilómetros, em vez do modelo mundial. Relê-se três vezes: na véspera por volta das vinte horas, de manhã ao acordar e uma última vez uma hora antes de pôr o barco na água. Se as três leituras concordam, a previsão é fiável; se se contradizem, guardam-se dois cenários. No briefing da manhã guardam-se cinco coisas: direção do vento, força média e rajadas, hora da mudança, maré e hora a que podem chegar um aguaceiro ou uma trovoada. O resto é ruído. Anotam-se estas cinco linhas no caderno, sempre da mesma maneira, para as poder comparar depois com a realidade.",
                  "O céu é um instrumento gratuito. O cúmulo é a nuvem branca de contornos nítidos, com forma de couve-flor: nasce do ar quente que sobe, e o vento que desce por baixo é muitas vezes mais forte do que o do dia anterior. Debaixo de um cúmulo há uma rajada, que se vê chegar como a mancha escura na água. Os cúmulos alinhados em ruas indicam um vento bem estabelecido na sua direção. Um rolo é uma nuvem comprida em forma de cilindro sob uma frente de aguaceiro: é o sinal de que chega um golpe de vento. O aguaceiro, a nuvem escura que arrasta uma cortina de chuva, traz vento mais forte, com uma mudança brusca nos minutos antes da chuva. Uma nuvem que cresce para cima a olhos vistos anuncia trovoada: não se discute, regressa-se. Olha-se para o céu a cada dez minutos, como se olha para a bússola.",
                  "No dia da regata decide-se com uma grelha escrita antes da partida. Nenhuma decisão a quente, quando se está cansado e a partida se aproxima. A grelha cabe em quatro linhas. Plano A: o lado do percurso que se quer jogar, com a razão. Plano B: o que se faz se o plano A estiver errado. O sinal que faz mudar de ideias: um facto preciso e mensurável, por exemplo «se o vento rodar mais de quinze graus para a esquerda durante dez minutos, passamos ao plano B». E o limite de segurança: a força do vento a partir da qual se regressa. Depois da regata preenche-se o caderno meteorológico: o que estava previsto, o que aconteceu, o plano jogado e o que se faria de outra maneira. Uma regata sem caderno não ensina nada; com vinte cadernos conhece-se o campo melhor do que qualquer modelo."],
            "q": "Está na linha de partida. O vento oscila dez graus em torno de 230°, a cada sete minutos. Acabou de passar a 240°, e o vento médio da manhã era 230°. Qual é a primeira coisa que faz e quando decide mudar de plano?",
            "a": "Compara-se com a média: 240° são dez graus para a direita, ou seja, o fim de uma oscilação, não uma rotação. Não se abandona o plano A por isso. O sinal que faz mudar de ideias está fixado de antemão: se o vento ficar em 240° mais de dez minutos sem voltar para 230°, já não é uma oscilação mas uma rotação persistente, e passa-se ao plano B indo para o lado de onde o vento roda.",
        },
        "balisage": {
            "t": "Balizagem e luzes",
            "p": ["A balizagem guia e avisa dos perigos. Na Europa segue-se o sistema AISM/IALA, região A. As marcas laterais ladeiam um canal; descrevem-se no sentido convencional, ao entrar num porto vindo do largo.",
                  "Marca de bombordo: vermelha, cilíndrica (deixa-se a bombordo). Marca de estibordo: verde, cónica (deixa-se a estibordo). Ao entrar vê-se vermelho à esquerda e verde à direita; ao sair, o contrário.",
                  "Uma marca cardinal tem o nome do lado onde está a água segura: uma cardinal Norte passa-se a norte dela. Norte: preta em cima, amarela em baixo; Sul: amarela em cima, preta em baixo; Este: preto-amarelo-preto; Oeste: amarelo-preto-amarelo.",
                  "Uma {bouee|bóia} preta com faixas vermelhas marca um perigo isolado (evita-se largamente); uma bóia de listas verticais vermelhas e brancas, águas navegáveis; uma marca amarela, uma zona especial.",
                  "De noite, um veleiro a navegar à vela mostra uma luz vermelha a bombordo, uma verde a estibordo e uma branca à popa; se tiver menos de 20 metros, pode reuni-las num único farol tricolor no topo do mastro. Assim que avança a motor, mesmo com as velas içadas, mostra as luzes de uma embarcação de propulsão mecânica: com o tricolor apagado, mostra as luzes de bordo, a luz de popa e uma «luz de topo», uma luz branca virada para a frente (setor de 225°) que não está necessariamente no ponto mais alto do mastro. Com menos de 12 metros, uma luz branca visível em todo o horizonte pode substituir a luz de topo e a de popa; as luzes de bordo mantêm-se acesas."],
            "q": "Entra no porto vindo do largo e vê uma bóia vermelha cilíndrica. Por que lado a deixa?",
            "a": "A bombordo (vermelho à esquerda ao entrar).",
        },
        "abordage": {
            "t": "Evitar o abalroamento no mar (COLREG)",
            "p": ["O COLREG é o regulamento internacional de 1972 para evitar abalroamentos no mar (RIEAM em português). Aplica-se a todas as embarcações, veleiros incluídos; durante uma regata, as regras de regata regem os concorrentes entre si (capítulos 9 a 11).",
                  "Três deveres precedem qualquer regra de prioridade: vigiar (regra 5), reconhecer o risco de abalroamento — se a marcação de uma embarcação que se aproxima não muda, o risco existe (regra 7) — e agir cedo e com decisão (regra 8).",
                  "Retenha dois papéis: a embarcação que deve afastar-se manobra cedo e com decisão; a outra mantém rumo e velocidade enquanto a primeira age.",
                  "Em resumo, à vela: vento por bordos diferentes, afasta-se o que o recebe por bombordo; pelo mesmo bordo, o de barlavento; quem alcança afasta-se; um barco a motor afasta-se de um veleiro."],
            "q": "Dois veleiros cruzam-se no mar, fora de regata. O primeiro recebe o vento por estibordo, o segundo por bombordo. Qual se afasta e segundo que regra?",
            "a": "O que recebe o vento por bombordo afasta-se (COLREG 12 a) i)).",
        },
        "depart": {
            "t": "Regata: a partida e o percurso",
            "p": ["Uma regata é organizada pela {comite-de-course|comissão de regata}, que, do seu {bateau-comite|barco da comissão}, coloca a {ligne-de-depart|linha de partida}: o espaço entre o barco da comissão e uma {marque-de-depart|marca de partida}. Antes do {signal-de-depart|sinal de partida} fica-se do lado de pré-partida da linha.",
                  "Se no sinal alguma parte do casco de um barco está do lado do percurso da linha, é uma {faux-depart|partida antecipada}: deve voltar e partir de novo. Se a comissão não consegue identificar os barcos, pode sinalizar uma {rappel-general|chamada geral}. Atenção: com a bandeira U ou a bandeira preta (RRS 30.3 e 30.4) não há chamada individual; um barco identificado com alguma parte do casco, no último minuto, no triângulo formado pelas extremidades da linha e pela primeira marca é desqualificado sem audiência, e voltar atrás não altera nada. Se a partida for repetida, essa desqualificação cai com a bandeira U, mas não com a bandeira preta.",
                  "O {parcours|percurso}, descrito nas instruções de regata, costuma ser: partida, bolina até à {bouee-au-vent|marca de barlavento}, descida para a {bouee-sous-le-vent|marca de sotavento} ou uma {porte|porta}, por vezes várias voltas, e {arrivee|chegada} na {ligne-d-arrivee|linha de chegada}."],
            "q": "Na sua partida, a comissão iça a bandeira X com um som. O que significa para si e o que faz?",
            "a": "É uma chamada individual (RRS 29): pelo menos um barco tem de voltar, não necessariamente o seu. Diz-lhe respeito se no sinal parte do seu casco estava do lado do percurso, ou se ainda tem de cumprir a regra 30.1 (bandeira I). Nesse caso volta até ter todo o casco do lado de pré-partida (passando por um prolongamento da linha se se aplicar a regra 30.1) e depois cruza a linha; até o fazer, não partiu.",
        },
        "priorites": {
            "t": "Regata: as prioridades",
            "p": ["Em regata, a parte 2 das {regles-de-course|regras de regata} diz quem deve afastar-se de quem. Bastam duas noções: a amura (capítulo 2) e a sobreposição. Um barco está «atrás» de outro quando o seu casco fica inteiramente atrás de uma linha perpendicular ao eixo do outro que passa pelo seu ponto mais à ré; senão, os barcos estão sobrepostos.",
                  "Leem-se as regras por ordem: amuras opostas (10); mesma amura, sobrepostos (11) ou sem sobreposição (12). A viragem (13) vem primeiro. As regras 14 a 17 limitam os direitos das regras 10 a 13.",
                  "Um barco com {priorite|prioridade} pode manter o rumo, mas não deve mudá-lo sem deixar ao outro espaço para se afastar. Se se julga que uma regra foi infringida, pode assinalar-se: é o {protestation|protesto}."],
            "q": "A está com amura a estibordo, B a bombordo; os rumos convergem. B vê que A não muda de rumo. Quem se afasta, segundo que regra? Que deve fazer A se vir que B não se afasta?",
            "a": "B afasta-se (RRS 10). A, embora com prioridade, deve evitar o contacto logo que seja claro que B não se afasta (RRS 14).",
        },
        "marques": {
            "t": "Regata: marcas, obstáculos e penalizações",
            "p": ["Nas marcas o jogo aperta-se. A zona é o círculo de três comprimentos de casco à volta da marca. Quando dois barcos devem deixar a marca do mesmo lado e um está na zona, aplica-se a regra 18.",
                  "O espaço na marca é o espaço para navegar até à marca e depois contorná-la pelo lado exigido. Os obstáculos (um rochedo, um barco fundeado…) têm regras próprias (19 e 20).",
                  "Um barco que julga ter infringido uma regra pode exonerar-se na água, sem esperar: faz uma {penalite|penalização} de duas {tour-de-penalite|voltas} (só uma para a regra 31). Senão, o outro barco pode protestar e um {jury|júri} decide depois da regata.",
                  "Seja qual for a regra, prima o desportivismo: não se ganha a fazer batota."],
            "q": "Dois barcos sobrepostos chegam a uma marca a deixar a bombordo; A está por dentro, B por fora, e um está na zona. Quem deve dar espaço na marca?",
            "a": "B, o barco exterior, dá a A, o interior, espaço na marca (RRS 18).",
        },
        "securite": {
            "t": "Segurança no mar",
            "p": ["Antes de partir: ler o {bulletin-meteo|boletim meteorológico}, verificar o material, dizer a alguém a hora prevista de regresso. A bordo, cada pessoa tem um colete de salvação adequado, que se veste quando as condições o exigem.",
                  "Três níveis de chamada em VHF, no canal 16 (escuta de socorro): MAYDAY (dito três vezes) para um perigo grave e iminente; PAN PAN para uma urgência sem perigo imediato; SÉCURITÉ para um aviso de navegação ou meteorológico.",
                  "Em França, o socorro no mar é coordenado pelos CROSS, contactáveis no canal 16 ou, de um telemóvel, no 196.",
                  "{homme-a-la-mer|Homem ao mar}: gritar «homem ao mar», lançar-lhe uma bóia, designar uma pessoa que nunca o perca de vista e dar o alarme. Há vários métodos de recuperação: aprenda um na prática, com um monitor."],
            "q": "Quando se usa MAYDAY e quando PAN PAN?",
            "a": "MAYDAY: perigo grave e iminente para uma pessoa ou o barco. PAN PAN: urgência sem perigo imediato, por exemplo uma avaria que se controla.",
        },
    },
    "revision": [
        ("Navega ao 270° (oeste) com vento de norte. Que andamento, que amura?", "O norte está à sua direita: o vento chega por estibordo, perpendicular — é o través, amura a estibordo."),
        ("A amplitude da maré é de 8 m. Quanto sobe a água durante a terceira hora da enchente?", "3/12 de 8 m = 2 m."),
        ("Dois veleiros estão na mesma amura; A está a barlavento de B. Quem se afasta, no mar fora de regata e depois em regata?", "A, nos dois casos: COLREG 12 a) ii) no mar, RRS 11 em regata (barcos sobrepostos)."),
        ("Que marca lateral se deixa a estibordo ao entrar no porto? E o que se diz em VHF perante um perigo grave e iminente?", "A verde, cónica. «MAYDAY», três vezes, no canal 16."),
    ],
}

TEXTES["de"] = {
    "titre": "Segel-Theoriekurs",
    "desc": "Ein kostenloser Segel-Theoriekurs in {n} Kapiteln: Vokabular, Kurse zum Wind, Kurs und Distanz, Gezeiten, Wetter, Betonnung, KVR/COLREG und Wettsegelbestimmungen (RRS 2025-2028), mit korrigierten Übungen.",
    "h1": "Segel-Theoriekurs",
    "intro": "Ein vollständiger, kostenloser Kurs, vom Vokabular des Bootes bis zu den Grundkenntnissen eines Küstenpatents, in {n} Kapiteln. Jedes Kapitel setzt nur die vorherigen voraus: lies sie der Reihe nach. Jede Regel wird mit ihrer genauen Nummer und Überschrift zitiert, mit dem, was sie verlangt; jedes Kapitel endet mit einer korrigierten Übung, der Kurs mit vier Wiederholungsfragen. Keine Anmeldung nötig.",
    "sommaire": "Inhalt — {n} Kapitel", "chap": "Kapitel", "regles": "Zitierte Regeln", "exo": "Übung", "corr": "Lösung",
    "haut": "↑ Inhalt", "rev": "Wiederholung des Kurses", "rev_intro": "Vier Fragen, die den ganzen Kurs aufgreifen.", "schema": "Schemata",
    "note": "Quellen: Racing Rules of Sailing 2025-2028 (World Sailing, {lien}); COLREG 1972 (IMO), mit den Überschriften des offiziellen englischen Textes; Betonnung IALA, Region A. Diese Zusammenfassungen ersetzen die Texte nicht, die maßgeblich sind; Sonderfälle werden nicht behandelt, und der Kurs ersetzt weder eine praktische Ausbildung noch die Prüfung.",
    "regles_texte": {
        "rrs:10": "Wenn Boote auf entgegengesetzten Bugen segeln, muss ein Boot auf Backbordbug einem Boot auf Steuerbordbug ausweichen.",
        "rrs:11": "Wenn Boote auf gleichem Bug und überlappend segeln, muss das Luvboot dem Leeboot ausweichen.",
        "rrs:12": "Wenn Boote auf gleichem Bug und nicht überlappend segeln, muss das achtern befindliche Boot dem voraus befindlichen Boot ausweichen.",
        "rrs:13": "Nach dem Durchgang durch den Wind weicht ein Boot den anderen aus, bis es hoch am Wind segelt; währenddessen gelten für es die Regeln 10, 11 und 12 nicht.",
        "rrs:14": "Ein Boot vermeidet Kontakt mit einem anderen, wenn es vernünftigerweise möglich ist; auch mit Wegerecht muss es handeln, sobald klar ist, dass das andere nicht ausweicht.",
        "rrs:15": "Erwirbt ein Boot Wegerecht, gibt es dem anderen zunächst Raum zum Ausweichen, es sei denn, es erwirbt es durch Handlungen des anderen.",
        "rrs:16": "Ändert ein Boot mit Wegerecht seinen Kurs, gibt es dem anderen Raum zum Ausweichen.",
        "rrs:17": "Wird ein achteres Boot innerhalb von zwei Rumpflängen in Lee eines Bootes auf demselben Bug überlappend, darf es nicht über seinen Raumkurs hinaus anluven, es sei denn, es passiert umgehend achtern das andere.",
        "rrs:18": "Müssen Boote eine Marke auf derselben Seite lassen und ist eines in der Zone (drei Rumpflängen), gibt das äußere Boot, wenn sie überlappen, dem inneren Raum an der Tonne.",
        "rrs:19": "Passieren überlappende Boote ein Hindernis, gibt das äußere Boot dem inneren Raum, zwischen ihm und dem Hindernis durchzufahren.",
        "rrs:20": "Ein Boot, das sich einem Hindernis nähert, kann um Raum zum Wenden rufen; das gerufene Boot wendet sofort oder antwortet „Wende“ und gibt dann diesen Raum.",
        "rrs:44": "Ein Boot, das eine Regel von Teil 2 oder Regel 31 verletzt haben könnte, kann sich entlasten, indem es nach Freikommen von den anderen umgehend eine Zwei-Drehungen-Strafe (jede Drehung umfasst eine Wende und eine Halse) ausführt; für Regel 31 genügt eine Drehung; bei schwerem Schaden oder erheblichem Vorteil ist die Strafe die Aufgabe.",
        "rrs:2": "Boote und ihre Eigner segeln nach den anerkannten Grundsätzen der Sportlichkeit und Fairness; ein Boot wird nach dieser Regel nur bestraft, wenn eindeutig feststeht, dass es sie verletzt hat.",
        "rrs:1": "Ein Boot oder Wettfahrtteilnehmer leistet jeder Person oder jedem Fahrzeug in Gefahr jede mögliche Hilfe.",
        "rrs:26": "Der Start folgt einer Signalfolge: Ankündigung fünf Minuten vor dem Startsignal (sofern Ausschreibung oder Segelanweisungen keine andere Zeit vorgeben), Vorbereitung vier Minuten vorher, Vorbereitungsflagge eine Minute vorher nieder, Start bei null; maßgeblich sind die optischen Signale, nicht der Ton.",
        "rrs:29": "Ist beim Startsignal eines Bootes ein Teil seines Rumpfes auf der Kursseite der Linie oder muss ein Boot Regel 30.1 erfüllen, setzt der Wettfahrtausschuss die Flagge X mit einem Schallsignal (Einzelrückruf), außer wenn Regel 30.3 oder 30.4 gilt. Kann er die betroffenen Boote nicht erkennen oder gab es einen Fehler im Startverfahren, kann er einen Allgemeinen Rückruf signalisieren (Ersatzwimpel mit zwei Schallsignalen).",
        "rrs:30": "Wurde die Flagge I gesetzt, muss ein Boot, von dem in der letzten Minute vor seinem Startsignal ein Teil des Rumpfes auf der Kursseite der Startlinie oder einer ihrer Verlängerungen ist, vor dem Start über eine Verlängerung der Linie segeln, bis sein Rumpf vollständig auf der Vorstartseite ist (Regel 30.1).",
        "rrs:28": "Ein Boot startet, segelt den in den Segelanweisungen beschriebenen Kurs und geht durchs Ziel.",
        "rrs:31": "Während der Wettfahrt berührt ein Boot keine Startmarke vor dem Start, keine Marke, die die Strecke beginnt, begrenzt oder beendet, und keine Zielmarke nach dem Zieldurchgang.",
        "col:5": "Jedes Fahrzeug hält jederzeit durch Sehen und Hören sowie mit allen verfügbaren Mitteln gehörigen Ausguck.",
        "col:7": "Ein Fahrzeug nutzt alle verfügbaren Mittel, um festzustellen, ob Kollisionsgefahr besteht; im Zweifel gilt sie als gegeben, insbesondere wenn sich die Peilung eines sich nähernden Fahrzeugs nicht merklich ändert.",
        "col:8": "Ein Manöver zur Kollisionsverhütung ist entschlossen, rechtzeitig und so groß, dass das andere Fahrzeug es erkennt; eine Folge kleiner Änderungen wird vermieden.",
        "col:12": "Zwei Segelfahrzeuge: Hat jedes den Wind von einer anderen Seite, muss das mit Wind von Backbord dem anderen ausweichen; haben beide ihn von derselben Seite, muss das Luvfahrzeug dem Leefahrzeug ausweichen.",
        "col:13": "Jedes Fahrzeug, das ein anderes überholt, muss dem überholten aus dem Weg gehen; überholend ist, wer sich von mehr als 22,5° achterlicher als querab nähert.",
        "col:14": "Begegnen sich zwei Maschinenfahrzeuge auf entgegengesetzten Kursen, ändert jedes seinen Kurs nach Steuerbord und sie passieren Backbord an Backbord.",
        "col:15": "Kreuzen sich die Kurse zweier Maschinenfahrzeuge, muss dasjenige, das das andere an seiner Steuerbordseite hat, ausweichen und möglichst nicht vor dessen Bug kreuzen.",
        "col:16": "Das ausweichpflichtige Fahrzeug handelt so früh wie möglich und entschlossen, um weit genug freizubleiben.",
        "col:17": "Das nicht ausweichpflichtige Fahrzeug behält Kurs und Geschwindigkeit bei; es darf manövrieren, sobald klar ist, dass das andere nicht ausweicht, und muss es, wenn die Kollision nicht mehr allein durch das Manöver des anderen vermieden werden kann.",
        "col:18": "Ein Maschinenfahrzeug in Fahrt muss einem Segelfahrzeug aus dem Weg gehen (und einem manövrierunfähigen, manövrierbehinderten oder fischenden Fahrzeug).",
        "col:25": "Ein Segelfahrzeug in Fahrt führt Seitenlichter (rot an Backbord, grün an Steuerbord) und ein weißes Hecklicht.",
    },
    "ch": {
        "vocabulaire": {
            "t": "Das Boot und sein Vokabular",
            "p": ["Eine Segelyacht wird durch ihre Teile beschrieben. Der {coque|Rumpf} ist der Körper des Bootes; der {etrave|Bug} ist sein vorderes, das {etambot|Heck} sein hinteres Ende. Das {pont|Deck} bedeckt ihn, und die {cockpit|Plicht} ist der Platz zum Steuern.",
                  "Blickt man nach vorn, ist {babord|Backbord} links (rotes Licht, nachts) und {tribord|Steuerbord} rechts (grünes Licht).",
                  "Der {mat|Mast} trägt die Segel: das {grand-voile|Großsegel}, am Mast und am {bome|Baum} befestigt, und vorn die {foc|Fock} oder die {genois|Genua}. Man setzt sie mit den {drisse|Fallen} und stellt sie mit den {ecoute|Schoten} ein. An Bord heißt ein Tau {bout|Leine}.",
                  "Unter Wasser begrenzt der {quille|Kiel} die Abdrift und sein {lest|Ballast} richtet das Boot auf; das {safran|Ruder}, bedient von der {barre|Pinne oder dem Rad}, lenkt es."],
            "q": "Du steuerst und blickst zum Bug. Auf welcher Seite ist Steuerbord, und welche Lichtfarbe führt sie nachts?",
            "a": "Rechts; das Steuerbordlicht ist grün (Backbord, links, führt das rote Licht).",
        },
        "vent": {
            "t": "Wind und Kurse zum Wind",
            "p": ["Der Wind wird nach der Richtung benannt, aus der er kommt: Nordwind weht nach Süden. Die Seite, von der er kommt, heißt {au-vent|Luv}; die gegenüberliegende {sous-le-vent|Lee}.",
                  "Eine Segelyacht kann nicht gegen den Wind fahren: beidseits dieser Richtung, auf etwa 45 Grad, liegt die {zone-de-non-vent|Segelverbotszone}. Sie fährt in allen anderen Richtungen, den {allure|Kursen zum Wind}.",
                  "Vom windnächsten zum windfernsten: {pres|hoch am Wind} (etwa 45° zum Wind), {bon-plein|angeluvter Halbwind}, {travers|Halbwind} (90°), {largue|raumer Wind} (etwa 120° bis 135°) und {vent-arriere|Vorwind} (180°).",
                  "Der Bug sagt, von welcher Seite der Wind kommt: {tribord-amures|Steuerbordbug}, wenn er von rechts kommt, {babord-amures|Backbordbug}, wenn von links.",
                  "An Bord spürt man den {vent-apparent|scheinbaren Wind}, die Summe aus dem {vent-reel|wahren Wind} und dem durch die Fahrt erzeugten Wind; er scheint mehr von vorn zu kommen als der wahre."],
            "q": "Der Wind kommt von rechts, senkrecht zur Bootsachse. Welcher Kurs, welcher Bug?",
            "a": "Halbwind, Steuerbordbug (der Wind kommt von Steuerbord).",
        },
        "manoeuvres": {
            "t": "Segel trimmen und manövrieren",
            "p": ["Die Segel werden nach dem Kurs eingestellt: man {border|holt dicht} (zieht die Schot an), um zum Wind zu gehen, man {choquer|fiert} (gibt Schot), um sich zu entfernen. Ein Segel, das {faseyer|killt}, ist zu weit gefiert.",
                  "Zum Richtungswechsel: {lofer|Anluven} heißt zum Wind drehen; {abattre|Abfallen} heißt vom Wind wegdrehen.",
                  "{virer|Wenden} heißt, den Bug durch den Wind zu führen; die Crew wird mit „{pare-a-virer|klar zur Wende}“ gewarnt. {empanner|Halsen} heißt, das Heck durch den Wind zu führen: der Baum schlägt über das Boot, was gefährlich ist; man ruft „{pare-a-empanner|klar zur Halse}“ und beachtet {attention-a-la-bome|Achtung, Baum}.",
                  "Frischt der Wind auf, {gite|krängt} das Boot stärker: man fiert die Schoten, luvt behutsam an oder {prendre-un-ris|reffte}, das heißt, man verkleinert die Fläche des Großsegels."],
            "q": "Der Wind frischt auf und das Boot krängt zu stark. Nenne zwei Maßnahmen zur Entlastung.",
            "a": "Schoten fieren (vor allem das Groß) und ein Reff einbinden; man kann auch etwas anluven, damit die Segel weniger ziehen.",
        },
        "cap": {
            "t": "Kurs, Distanz und Karte",
            "p": ["Der {cap|Kurs} ist die Richtung des Bootes, in Grad von 0 bis 360 ab Nord: 090° ist Ost, 180° Süd, 270° West.",
                  "Der {noeud-vitesse|Knoten} ist die Geschwindigkeitseinheit: eine Seemeile pro Stunde. Eine Seemeile sind 1 852 Meter, eine Breitenminute, die man am senkrechten Maßstab der Karte abliest. Distanz = Geschwindigkeit × Zeit.",
                  "Der Kompass gibt den Kompasskurs. Um die Ablenkung (bootsspezifisch) korrigiert ergibt er den missweisenden Kurs; um die Missweisung (Abweichung zwischen magnetisch Nord und rechtweisend Nord, in der Karte angegeben) korrigiert den rechtweisenden Kurs, also die Richtung der Bootslängsachse bezogen auf rechtweisend Nord. Um einen Punkt zu erreichen, zeichnet man in die Karte den Kurs ein, der über Grund gefahren werden soll; daraus leitet man den zu steuernden rechtweisenden Kurs ab und berücksichtigt dabei Strom und Windabdrift. Westliche Missweisung zählt negativ: rechtweisend = missweisend + Missweisung.",
                  "Der Wind drückt das Boot seitlich weg von der Richtung, in die es zeigt: das ist die {derive|Abdrift}; der Weg relativ zum Wasser heißt Kurs durchs Wasser. Der Strom dagegen bewegt die Wassermasse selbst und das Boot mit ihr. Aus dem Kurs durchs Wasser und dem Strom, jeweils mit Richtung und Geschwindigkeit, ergibt sich der {route-fond|Kurs über Grund}, der tatsächlich über Grund gefahrene Weg, der vom gesteuerten Kurs abweichen kann."],
            "q": "Du fährst 6 Knoten. Wie lange brauchst du für 15 Seemeilen?",
            "a": "15 ÷ 6 = 2,5 Stunden, also 2 h 30.",
        },
        "marees": {
            "t": "Gezeiten und Strömungen",
            "p": ["Die {maree|Tide} ist das Steigen und Fallen des Meeres, etwa zweimal am Tag. Das Wasser steigt während der {flot|Flut} bis zum {pleine-mer|Hochwasser}, dann fällt es während der {jusant|Ebbe} bis zum {basse-mer|Niedrigwasser}. Zwischen Hoch- und Niedrigwasser vergehen etwa sechs Stunden.",
                  "Der {marnage|Tidenhub} ist der Höhenunterschied zwischen Hoch- und Niedrigwasser. Zur {etale|Stauwasserzeit}, beim Kentern, gibt es fast keinen Gezeiten{courant|strom}.",
                  "Die Zwölftelregel schätzt die Höhe im Tidenverlauf: vom Tidenhub steigt das Wasser in der ersten Stunde 1/12, in der zweiten 2/12, in der dritten 3/12, in der vierten 3/12, in der fünften 2/12, in der sechsten 1/12.",
                  "Der Gezeitenstrom trägt das Boot: mitlaufend hilft er, gegenan bremst er. Läuft der Strom gegen den Wind, wird die See kürzer und steiler."],
            "q": "Der Tidenhub beträgt 6 m. Wie weit ist das Wasser nach zwei Stunden Flut gestiegen?",
            "a": "1/12 + 2/12 = 3/12, also 1/4 von 6 m: 1,5 m.",
        },
        "meteo": {
            "t": "Das Wetter",
            "p": ["Die {beaufort|Beaufort}-Skala stuft den Wind von 0 bis 12 ein: Stärke 4 = 11 bis 16 Knoten, Stärke 6 = 22 bis 27 Knoten, Stärke 8 = 34 bis 40 Knoten (Sturm). Ab Stärke 6 braucht das Segeln Erfahrung.",
                  "Ein {anticyclone|Hoch} ist ein Hochdruckgebiet (über etwa 1 013 hPa): stabiles Wetter, schwacher Wind. Ein {depression|Tief} ist ein Tiefdruckgebiet: Wolken, Regen, stärkerer Wind. Auf der Nordhalbkugel dreht der Wind im Uhrzeigersinn um ein Hoch und gegen den Uhrzeigersinn um ein Tief.",
                  "Vor dem Auslaufen liest man den {bulletin-meteo|Wetterbericht}: mittlerer Wind, {rafale|Böen}, Seegang. Eine {grain|Regenbö} ist ein kurzer Windstoß mit Regen; bei einem {orage|Gewitter} läuft man ein.",
                  "In Küstennähe weht im Sommer die {brise-de-mer|Seebrise} nachmittags zum Land; die {brise-de-terre|Landbrise} nachts aufs Meer. Die {houle|Dünung} ist eine lange, weither kommende Welle; der {clapot|Kabbelsee} ist eine kurze, ungeordnete See."],
            "q": "Der Bericht meldet „Wind Stärke 6, Böen 8“. Rechne Stärke 6 in Knoten um und sage, was Stärke 8 bedeutet.",
            "a": "Stärke 6: 22 bis 27 Knoten. Stärke 8: 34 bis 40 Knoten, ein Sturm — für eine Anfängercrew zu meiden.",
        },
        "meteo-offshore": {
            "t": "Das Wetter auf hoher See",
            "p": ["Auf hoher See verschwindet alles, was an der Küste schützte: kein Küstenwetterbericht alle drei Stunden über UKW (das Bordfunkgerät mit kurzer Reichweite), kein Hafen, in den man vor dem Winddreher flüchten kann. Eine Überfahrt dauert drei bis zehn Tage oder mehr, und die Vorhersage ist kein Dienst mehr, den man hört, sondern ein Vorrat, den man mitnimmt, wie Wasser oder Diesel. Man füllt das Schiff vor dem Ablegen mit Windkarten für zehn Tage und weiß schon, wann man sie durch frische ersetzt. Eine Vorhersage altert schnell: je älter, desto unzuverlässiger. Die Frage des Seglers ändert sich von „Wie wird das Wetter morgen?“ zu „Wessen bin ich sicher, und bis wann?“.",
                  "Die GRIB-Datei ist der Träger dieses Vorrats: eine sehr kompakte Binärdatei, die für jeden Punkt eines über die Karte gelegten Gitters den vorhergesagten Wind, den Luftdruck und manchmal Wellen, Strom oder Wolken enthält, für jeden Zeitschritt (alle drei oder sechs Stunden). Man wählt ein Gebiet, etwa zwanzig mal zwanzig Grad, eine Auflösung, die Parameter und einen Vorhersagezeitraum, also wie weit in die Zukunft die Vorhersage reicht. Die Größe hängt davon ab: Wind und Druck über drei Tage passen in einige Dutzend Kilobyte, Wind, Wellen und Strom über zehn Tage in einige hundert. Diese Größe entscheidet, ob die Datei über eine langsame Satellitenverbindung kommt. Jedes Modell aktualisiert sich in Zyklen, „Läufen“ genannt, die wichtigen viermal täglich: Man lädt den neuesten und notiert immer die Ausgabezeit, denn ein GRIB ohne Zeitangabe ist wertlos.",
                  "Ein GRIB ist nur die Ausgabe eines Modells, und es gibt mehrere Globalmodelle. Jedes zerlegt die Atmosphäre in ein Gitter aus Quadraten, sein Maschennetz: je kleiner die Quadrate, desto feiner das Detail. Das amerikanische GFS (NOAA) hat etwa 25 Kilometer Maschenweite und rechnet bis sechzehn Tage, doch nur die ersten sieben bis zehn sind verlässlich. Das IFS des Europäischen Zentrums ECMWF hat rund neun Kilometer und gilt auf zehn Tage als das beständigste. Das deutsche ICON (DWD) hat dreizehn Kilometer und endet nach etwa siebeneinhalb Tagen. Alle drei haben bekannte Neigungen: Ein grobes Netz glättet Böen und unterschätzt starken Wind in einer Enge, etwa an einem Kap. Vor allem: Wenn zwei Modelle auseinanderlaufen, ist das kein Problem, sondern eine Information. Wie zwei Freunde, die verschiedene Wege zum selben Hafen nennen, sagt ihr Widerspruch, dass die Atmosphäre an diesem Tag instabil ist, man also Reserve halten muss.",
                  "Ensembles treiben den Gedanken weiter: Das Modell wird zwanzig- bis fünfzigmal mit winzigen Änderungen am Start gerechnet, jeder Lauf heißt Mitglied. Bleiben die Mitglieder beisammen, ist die Vorhersage verlässlich; fächern sie auf, ist sie es nicht. Diese Streuung misst das Vertrauen und wird im Ensemble-Meteogramm gelesen: eine Kurve je Mitglied, das Bündel wird mit der Zeit breiter. Vorsicht beim Mittelwert: Zieht die Hälfte der Mitglieder das Tief nördlich Ihres Kurses durch und die andere Hälfte südlich, meldet der Mittelwert einen mäßigen Wind, den niemand erleben wird. Das ist der Kurs, der um eine Insel herum mitten hindurch führt, über die Felsen. Selbst das mittlere Szenario kann lügen. Man liest also den ganzen Fächer, sucht das schlimmste plausible Szenario und entscheidet, ob Schiff und Crew es aushalten.",
                  "Auf der Druckkarte muss man erkennen, was in sechsunddreißig Stunden kommt. Ein Tief ist ein Zentrum niedrigen Drucks, erkennbar an eng liegenden Isobaren (Linien gleichen Drucks, in Hektopascal): je enger, desto stärker der Wind. Zuerst kommt die Warmfront: Das Barometer fällt, der Himmel überzieht sich mit Cirren und wird dicht, Regen setzt ein, und auf der Nordhalbkugel dreht der Wind nach rechts. Die Kaltfront folgt: eine Böenlinie, ein plötzlicher Winddreher mit mehr Wind, dann klarer Himmel und steigender Druck. In den Tropen ändert sich das Bild: Die Passate sind beständige Winde aus Nordost (nördlich des Äquators) oder Südost (südlich davon), fünfzehn bis fünfundzwanzig Knoten, tagelang. Sie treffen sich in der innertropischen Konvergenzzone, den Kalmen, einem Band aus Flaute und heftigen Böen bei etwa 5° Nord, das man an der schmalsten Stelle quert.",
                  "Wetter ohne Netz zu empfangen ist eine eigene Kunst. Auf Kurzwelle (HF, Reichweite von tausenden Meilen) empfängt man kostenlos Wetterfax, Karten, die Stationen wie Northwood oder Pinneberg als Bilder senden: Man braucht Empfänger, Decoder und Geduld, und die Karten sind Analysen, keine Dateien zum Vergrößern. Über Iridium-Satellit sendet und empfängt ein Telefon oder Gerät komprimierte E-Mails: Man fordert per Mail ein GRIB bei einem automatischen Server an, die Antwort kommt in wenigen Minuten, für einige Euro je Megabyte und mit der Geschwindigkeit eines Modems der Neunzigerjahre. Die Kurzwellen-Mail ist sehr langsam, funktioniert aber überall. NAVTEX ist ein Empfänger, der Sicherheitsmeldungen und Berichte auf fester Frequenz ausdruckt, doch die Reichweite übersteigt kaum zweihundert bis dreihundert Meilen: Auf hoher See schweigt er, und ein anderer Satellitendienst, SafetyNET, verbreitet die Warnungen. Was nicht funktioniert: sich jenseits weniger Meilen auf 4G zu verlassen oder auf nur einen Weg. Man nimmt zwei Quellen mit, testet sie vor der Abreise und führt Buch darüber, was sie vorhergesagt haben."],
            "q": "Das GRIB von gestern kündigte in 48 Stunden Südwestwind mit 25 Knoten an. Heute früh meldet ein zweites Modell für dieselbe Stunde 40 Knoten. Was tun Sie?",
            "a": "Man wählt keines zufällig aus und bildet auch keinen Mittelwert. Der Widerspruch ist eine Information: Die Atmosphäre ist instabil. Man prüft die Ausgabezeit beider Dateien, schaut ins Ensemble, um die Streuung abzuschätzen, und bereitet das Schiff auf das härtere Szenario (40 Knoten) vor: früh gerefft, Kurs weit weg vom Gebiet, Ausweichplan.",
        },
        "meteo-lac": {
            "t": "Das Wetter auf dem See",
            "p": [
                "Ein See hat weder Tide noch Dünung von der offenen See: Die Welle, die man sieht, baut der Wind an Ort und Stelle auf, und sie fällt fast sofort, wenn er nachlässt. Die Wasserfläche ist schmal, oft vier oder fünf Kilometer breit, und tausend Meter hohe Berge säumen sie in zwei Kilometern Abstand vom Ufer. Dieses Relief ist ein zweiter Motor: Es erwärmt, es kühlt ab, es bündelt den Wind oder schneidet ihn ab. Stellen Sie sich eine Badewanne vor, die von Mauern umgeben ist: Das Wasser bleibt glatt oder gerät plötzlich in Bewegung, je nachdem, was die Mauern tun. Darum sagt die Vorhersage vom Vortag über den Nachmittag fast nichts. Sie gibt den mittleren Wind einer Region an, also die Art des Tages: beständiger Wind, Brise oder Gewitter. Die genaue Uhrzeit und den genauen Ort liest man vor Ort, am Wasser.",
                "Die Brise ist der Motor des Sees. Eine thermische Brise ist ein Wind, der aus einem Temperaturunterschied entsteht. Morgens haben Wasser und Land ungefähr dieselbe Temperatur, und der See liegt glatt. Dann erwärmt die Sonne die Hänge und das Tal viel schneller als das Wasser: Die warme Luft steigt dort auf, und die kühlere Luft vom See rückt nach. Das ist der Talwind, der zu den Bergen hinaufströmt. Er setzt gegen elf Uhr oder mittags ein, erreicht zwischen fünfzehn und sechzehn Uhr sein Maximum, oft acht bis fünfzehn Knoten, und lässt nach, wenn die Sonne sinkt. Abends kehrt sich die Strömung manchmal um: Die an den Hängen abgekühlte Luft fließt zum Wasser zurück; auf dem Genfersee heißt der, der vom Jura herabstürzt, Joran. Man muss ihn vom Gradientwind unterscheiden, den die großräumige Druckkarte zeichnet, wie die Bise, der Nordostwind, der stundenlang über den ganzen See weht, bei Tag und bei Nacht. Der Gradientwind hat eine Dauer, die Brise hat einen Fahrplan: Ist der erste stark, erdrückt er die zweite.",
                "Die Ufer verbiegen den Wind. Unter einer Landspitze muss die Luft um die Spitze herum und wird eingeengt, wie das Wasser in einem zusammengedrückten Gartenschlauch: Auf einigen hundert Metern legt der Wind manchmal eine Windstärke zu. Hinter einem hohen Ufer (Felswand, Wald, Stadt) ist es umgekehrt: Der Windschatten ist die Zone hinter einem Hindernis, in der der Wind geschwächt und unregelmäßig ist. Er reicht das Zehn- bis Fünfzehnfache der Hindernishöhe weit, und ein hundert Meter hoher Hang kann vor seinem Ufer über einen Kilometer tote Wasserfläche lassen. Schließlich die Fallböe aus der Schlucht: Die kalte Luft der Hänge fließt wie Wasser im Bett einer Schlucht und bricht plötzlich auf den See hinaus. Man sieht sie als dunklen Fleck auf dem Wasser kommen, dann trifft sie mit zwanzig Grad Winddrehung und zehn Knoten mehr ein. Bevor man sich einem Ufer nähert, sucht man auf der Karte nach Landspitzen, Schluchten und Tälern, die quer zum Ufer verlaufen.",
                "Das Gewitter am späten Nachmittag entsteht aus der Wärme und der Feuchtigkeit, die sich im Lauf des Tages angesammelt haben. Die warme Luft steigt sehr hoch und bildet eine Cumulonimbus-Wolke, eine riesige Wolke, die mehr als zehn Kilometer hoch werden kann. Auf einem Bergsee kommt es oft zwischen sechzehn und neunzehn Uhr, nach einem schwülen Tag. Drei Zeichen sieht man etwa vierzig Minuten vorher. Eins: eine Quellwolke, die wie ein Turm nach oben wächst, deren Basis dunkel wird und deren Spitze sich zum Amboss abflacht. Zwei: Der Wind lässt nach, die Luft wird schwer, dann kommt vor dem Regen ein kalter, brutaler Wind aus der Wolke, manchmal gegen die Brise. Drei: fernes Grollen oder Blitze; man zählt die Sekunden zwischen Blitz und Donner, drei Sekunden sind ein Kilometer. Beim ersten Zeichen wird nicht diskutiert: Kurs auf den Hafen, Segel reduzieren, Westen anlegen. Die Crew sitzt tief im Boot, weg vom Mast und den Wanten. Man versucht nicht, vor der Wolke noch quer über den See zu rennen, und man setzt sich nicht in den Lee einer Felswand.",
                "Die Vorhersage, die wirklich nützt, verbindet ein Modell und die Augen. AROME ist das Modell von Météo-France mit einer Maschenweite von 1,3 Kilometern: Es teilt das Land in Quadrate von 1,3 Kilometern Seitenlänge und rechnet mehrmals täglich neu. Es sieht die großen Reliefformen, die Täler, das Prinzip der Brise und den Moment, in dem sich ein Gewitter bildet. Es sieht keine dreihundert Meter breite Landspitze, keine Schlucht und nicht den Windschatten einer Baumreihe. Kein Modell löst den Wind auf fünfhundert Meter auf: In dieser Größenordnung entscheidet das Lokale. Man ergänzt also mit Messstationen, Windmessern am Wasser, die alle zehn Minuten den gemessenen Wind liefern. Man schaut auf die Webcams der Häfen, die den Zustand des Wassers zeigen. Man ruft den Club oder die Hafenmeisterei an und fragt die Segler vor Ort, die hier seit zwanzig Jahren fahren: Sie wissen, was keine Karte sagt. Man kreuzt immer mindestens drei Quellen, bevor man das Boot belädt.",
                "Entscheiden heißt, zwischen drei Antworten zu wählen. Auslaufen: Bericht, Stationen und Himmel erzählen dieselbe Geschichte, und kein Gewitter ist angekündigt. Verkürzen: Ein Zweifel bleibt, zum Beispiel eine Quellwolke, die sich vor Mittag über dem Kamm auftürmt; man bleibt in Hafennähe, segelt kurze Schläge und legt die Rückkehrzeit vor dem Auslaufen fest, nicht erst, wenn man müde ist. Zurückkehren: das erste Gewitterzeichen oder ein beständiger Wind über der Grenze, die man sich gesetzt hat. Bleibt die Uhrzeit des Blicks. Bis zum Slippen schaut man auf den Bildschirm: Er hinkt zwanzig bis dreißig Minuten hinterher, aber er bereitet den Tag vor. Sobald man auf dem Wasser ist, vor allem nach fünfzehn Uhr, entscheidet der Himmel, nicht das Telefon: Der Himmel ist live. Man hebt den Kopf alle zehn Minuten, so wie man auf den Kompass schaut.",
            ],
            "q": "Es ist 16:10 Uhr auf einem Bergsee. Der Bericht kündigte eine thermische Brise von zehn Knoten und ein geringes Gewitterrisiko an. Der Wind lässt plötzlich nach, die Luft wird schwer, und eine Quellwolke über dem Kamm ist zu einem dunklen Turm aufgestiegen. Was tun Sie, und warum sofort?",
            "a": "Man kehrt sofort um. Nachlassender Wind, schwere Luft und eine Quellwolke, die als Turm aufsteigt, sind die Zeichen, die dem Gewitter etwa vierzig Minuten vorausgehen: Jetzt ist der Moment zu handeln, nicht auf den Donner zu warten. Man reduziert die Segel, legt die Westen an, lässt die Crew tief und weg vom Mast sitzen und nimmt Kurs auf den Hafen. Der Bericht nannte ein geringes Risiko, aber er gibt einen regionalen Mittelwert: Der Himmel dagegen ist live.",
        },
        "meteo-cotier": {
            "t": "Das Küstenwetter",
            "p": ["Der Küstenwetterbericht ist der Text, den der Wetterdienst für den Seestreifen bis 20 Meilen vor der Küste veröffentlicht. Man liest ihn im Internet, hört ihn im UKW-Seefunk (VHF, dem Bordfunk), und NAVTEX, ein Empfänger, der Seewarnungen ausdruckt, empfängt ihn ohne Telefonleitung. Für die nächsten 24 Stunden nennt er den mittleren Wind in Beaufort, den Seegang, die Sicht und die Tendenz. Was er sagt: ein Mittel über ein Gebiet von mehreren Dutzend Meilen Küste. Was er verschweigt: den Wind in Ihrer Bucht, die genaue Stunde einer Böe, die See über einer Tiderinne. Es ist wie die Durchschnittstemperatur eines Landes: Sie sagt nicht, ob es vor Ihrer Tür kalt ist. Man gleicht also ab: den Morgenbericht mit dem vom Vorabend, den sichtbaren Himmel, eine zweite Quelle und den Seefunk unterwegs, der Sturmwarnungen sendet, sobald sie herauskommen. Ein Bericht mit Stärke 5 kann am Ende einer Enge Stärke 7 verbergen.",
                  "Der Gezeitenstrom ist der Wasserfluss, den die Tide entlang der Küste schiebt. Läuft er in Windrichtung, wird die See länger und flacher. Läuft er gegen den Wind, bremst er den Fuß jeder Welle, die sich aufsteilt: Die See wird kurz und steil, und die Kabbelsee, eine kurze, ungeordnete See, kann ein Boot zerschlagen, das zu schnell hineinfährt. Stellen Sie sich ein Laufband vor, das auf Sie zukommt: Je schneller es läuft, desto ruckartiger werden Ihre Schritte. Die Passage, eine enge Rinne zwischen zwei Inseln oder Bänken, und die Barre, eine flache Sand- oder Felsschwelle vor einer Hafeneinfahrt, sind die schlimmsten Stellen: Das Wasser wird dort zusammengedrückt, und die Dünung baut sich auf und bricht, vor allem bei Ebbe, wenn der Strom gegen die einlaufende Dünung ausläuft. Man passiert bei Stillwasser, wenn der Strom steht, oder mit günstigem Strom, nie gegen Wind und Dünung zugleich.",
                  "Die Küste macht ihren eigenen Wind. Die Seebrise entsteht durch einen Wärmeunterschied: Nachmittags erwärmt sich das Land, die warme Luft steigt auf, und kühle Seeluft strömt nach, manchmal mit 10 bis 15 Knoten. Sie setzt gegen Mittag ein und schläft abends ein. Nachts kühlt das Land schneller ab als das Wasser, und die Bewegung kehrt sich um: Das ist die Landbrise, schwächer. Hinter einer Steilküste oder hohen Küste lässt der Windschatten, der Bereich, in dem das Relief den Wind abschneidet, trügerische Flaute und Wirbel über eine Strecke, die ein Mehrfaches der Hindernishöhe beträgt. Zwischen zwei Landspitzen oder in einer Enge wird der Wind gepresst wie Wasser in einem zusammengedrückten Gartenschlauch und gewinnt oft eine Windstärke. An der Spitze eines Kaps umströmt er das Relief beschleunigend, böig, und fällt dahinter ab. Man erkennt diese Zonen an der Wasserfarbe: dunkler, wo es weht.",
                  "Nebel entsteht, wenn warme, feuchte Luft über kälteres Wasser zieht: Ihr Wasserdampf kondensiert zu Tröpfchen, wie Beschlag auf einer kalten Scheibe. Im Frühjahr und Frühsommer ist es Advektionsnebel, der mit dem Wind kommt und tagelang bleiben kann. In einer klaren, ruhigen Nacht ist es Strahlungsnebel, der über abgekühltem Land entsteht, in einer Flussmündung oder einem Hafen, und sich mit der Sonne hebt. Die Zeichen: schwacher Wind, sehr feuchte Luft, Lufttemperatur fast gleich der Wassertemperatur, ein Bericht mit Dunst oder verminderter Sicht. An Bord handelt man, bevor man nichts mehr sieht. Man schaltet die Positionslichter ein, legt Rettungswesten an, fährt langsamer, stellt einen Ausguck am Bug auf, der nicht mit der Crew plaudert, und gibt das Nebelsignal eines Segelschiffs in Fahrt: ein langer Ton, dann zwei kurze, alle zwei Minuten. Man notiert die GPS-Position, verlässt die Fahrwasser, in denen Schiffe fahren, und ankert abseits, wenn die Sicht auf wenige Bootslängen sinkt.",
                  "Eine Welle beschreibt man mit drei Zahlen. Die Höhe: von Kamm zu Tal. Die Periode: die Sekunden zwischen zwei Kämmen. Die Richtung: woher sie kommt. Die Periode ändert alles. Eine Welle von eineinhalb Metern mit 12 Sekunden Periode ist eine lange Dünung: Das Boot hebt und senkt sich sanft. Dieselbe Höhe mit 5 Sekunden Periode ist eine kurze Kabbelsee, die alle fünf Sekunden an den Rumpf schlägt, die Crew durchschüttelt und das Boot stampfen lässt. Bei gleicher Höhe trägt die lange Dünung zudem viel mehr Energie: Auf flachem Grund steilt sie sich auf und bricht mit weit größerer Kraft. Die Welle von der Seite lässt das Boot rollen, und ein Brecher kann es umlegen: Man ändert den Kurs, um sie im 45-Grad-Winkel zu nehmen. Die Welle von hinten schiebt das Boot, das surft: Das Ruder wird hart, das Boot kann ausbrechen oder unvermittelt halsen. Man reduziert Segel, hält das Ruder fest und kontrolliert die Geschwindigkeit.",
                  "Ein nahendes Tief kündigt sich durch den Druck an. Das Barometer misst den Luftdruck in Hektopascal, hPa. Ein langsames Fallen, ein hPa pro Stunde, warnt vor auffrischendem Wind; sechs hPa in drei Stunden vor einem nahen Sturm. Die Reihenfolge der Zeichen ist fast immer gleich. Zuerst eine lange Dünung von weit her, vor jedem Wind. Dann dünne weiße Wolken hoch oben, Zirren, und ein verschleierter Himmel mit Hof um die Sonne. Dann verdichtet und senkt sich der Himmel, das Barometer stürzt, Regen setzt ein, und der Wind dreht. Zwischen zwei Störungen ist das Wetterfenster die ruhige Spanne, die erlaubt, heimzukehren oder ein Kap zu runden. Man misst sie im Voraus, mit dem Bericht. Den Zufluchtshafen legt man vor dem Auslaufen fest, bei klarem Wetter, nicht im Regen: Man notiert ihn, kennt seine Einfahrt, bei welchem Tidenstand sie befahrbar ist und vor welchem Wind er schützt. Wenn die lange Dünung kommt und das Barometer fällt, wird nicht diskutiert: Man läuft ein.",
                  ],
            "q": "Sie segeln in einer Bucht. Der Bericht meldet Westwind Stärke 4. In drei Stunden fällt der Druck von 1 018 auf 1 012 hPa, und aus Südwest läuft eine lange Dünung ein. Ihr Zufluchtshafen wird durch eine nach Westen offene Passage angelaufen, und die Tide läuft ab. Was tun Sie, und warum?",
            "a": "Sechs hPa in drei Stunden: Ein Sturm ist nah, und die lange Dünung, die dem Wind vorausläuft, bestätigt es. Man läuft sofort ein, bevor der Wind die See aufbaut. Die Passage liegt nach Westen und der Ebbstrom läuft gegen die Dünung aus: der schlimmste Moment, eine steile, brechende See. Man plant die Ankunft also für Stillwasser oder den Beginn der Flut; geht das nicht, wählt man einen anderen, vor Westwind geschützten Hafen, im Voraus festgelegt.",
        },
        "meteo-regate": {
            "t": "Das Regattawetter",
            "p": ["Der Wind auf dem Wasser ist nicht der Wind des Modells. Das Modell ist eine Computerrechnung auf einem Raster von mehreren Kilometern: Es liefert einen Mittelwert, nicht den Wind unter Ihrem Bug. Auf dem Wasser liest man das Regattafeld. Drei Quellen ergänzen sich. Der Verklicker, ein kleines Band an der Mastspitze, zeigt, woher der Wind genau jetzt kommt. Die Bö ist ein Gebiet mit stärkerem Wind: Man sieht sie als dunklen Fleck auf dem Wasser, wo die Oberfläche rauer ist, während helles, glattes Wasser wenig Wind bedeutet. Und die anderen Boote: ein Segel, das plötzlich krängt, ein Konkurrent, der in der Ferne beschleunigt, sind Information umsonst. Vor dem ersten Signal segelt man Probeschläge und notiert mit dem Kompass den Am-Wind-Kurs auf jedem Bug. Das ist Ihre Messung des Tages, viel verlässlicher als jede Website.",
                  "Der Wind weht nie gerade wie ein Lineal: Er dreht. Eine Oszillation ist ein regelmäßiges Hin und Her um eine mittlere Richtung, zum Beispiel zehn Grad nach rechts, dann zehn nach links, alle fünf bis zehn Minuten. Eine anhaltende Winddrehung ist eine dauerhafte Änderung: Der Wind dreht und kommt nicht zurück. Das ist nicht dasselbe, und man segelt es nicht gleich. Bei einer Oszillation wendet man, wenn der Wind einen abfallen lässt: Man wird auf einem Bug abgelenkt, und der andere Bug wird besser. Bei einer anhaltenden Drehung geht man auf die Seite, von der der Wind dreht, denn dort kommt er zuerst an. Die bevorzugte Seite ist die, die der Luvtonne näher kommt. Stellen Sie sich eine Treppe vor: Jedes Mal, wenn Sie den richtigen Bug nehmen, steigen Sie eine Stufe höher als die anderen. Eine Seite zu wählen heißt, diese Stufen zu gewinnen, und sie zu verlieren, wenn man sich irrt.",
                  "Küste, Bäume und Gebäude verbiegen den Wind. Der Windschatten ist das Gebiet hinter einem Hindernis, wo der Wind schwach und wirr ist, bis zu einer Entfernung von etwa dem Zehnfachen der Hindernishöhe. Eine Klippe, eine Pappelreihe, eine Halle oder der Rumpf eines Frachters: Man vermeidet es, dahinter durchzufahren. Umgekehrt beschleunigt der Wind, wenn er kanalisiert wird: zwischen zwei Inseln, entlang eines Tals, am Ende einer Mole, wie Wasser in einem zusammengedrückten Schlauch. Der Landeffekt ist eine Winddrehung nahe der Küste, verursacht durch die Erwärmung des Landes und durch Reibung, die die Luft am Boden bremst. Der Wind dreht dort oft um etwa zwanzig Grad. Schließlich ist die Küstenablenkung der Wind, der sich wegdreht, wenn man zu nah kommt: Man sitzt fest und sieht die anderen vorbeiziehen. Man studiert das Relief am Vorabend in der Karte und bestätigt es beim Einsegeln auf dem Wasser.",
                  "Die Vorhersage vom Vorabend bereitet den Tag vor. Man wählt eine vertrauenswürdige Quelle, oft den Bericht des amtlichen Wetterdienstes, und ein feinmaschiges Modell, das die Region in Quadrate von wenigen Kilometern teilt, statt des Weltmodells. Man liest sie dreimal: am Vorabend gegen zwanzig Uhr, morgens beim Aufwachen und ein letztes Mal eine Stunde vor dem Ablegen. Stimmen die drei Lesungen überein, ist die Vorhersage verlässlich; widersprechen sie sich, behält man zwei Szenarien. Bei der Morgenbesprechung behält man nur fünf Dinge: Windrichtung, mittlere Stärke und Böen, Zeitpunkt der Änderung, Gezeit und die Zeit, zu der eine Regenbö oder ein Gewitter kommen kann. Der Rest ist Rauschen. Diese fünf Zeilen notiert man jeden Tag gleich im Heft, um sie später mit der Wirklichkeit zu vergleichen.",
                  "Der Himmel ist ein kostenloses Messinstrument. Die Quellwolke, der Cumulus, ist die weiße Wolke mit scharfen Rändern in Blumenkohlform: Sie entsteht, wo warme Luft aufsteigt, und der Wind, der darunter herabkommt, ist oft stärker als der Wind des Vortags. Unter einem Cumulus liegt eine Bö, die man als dunklen Fleck auf dem Wasser kommen sieht. In Straßen aufgereihte Cumulus zeigen einen gut ausgeprägten Wind in ihrer Richtung an. Eine Rollwolke ist eine lange zylinderförmige Wolke unter einer Böenfront: Sie ist das Zeichen, dass eine Bö naht. Die Regenbö, die dunkle Wolke mit einem Regenvorhang, bringt stärkeren Wind, mit einer plötzlichen Drehung in den Minuten vor dem Regen. Eine Wolke, die sichtbar nach oben anschwillt, kündigt ein Gewitter an: Man diskutiert nicht, man läuft ein. Man schaut alle zehn Minuten zum Himmel, wie man zum Kompass schaut.",
                  "Am Regattatag entscheidet man mit einem Raster, das vor dem Start aufgeschrieben wurde. Keine Entscheidungen aus dem Affekt, wenn man müde ist und der Start näher rückt. Das Raster passt in vier Zeilen. Plan A: die Seite der Bahn, die man spielen will, mit dem Grund. Plan B: was man tut, wenn Plan A falsch ist. Das Signal, das einen umdenken lässt: eine genaue, messbare Tatsache, zum Beispiel „dreht der Wind zehn Minuten lang mehr als fünfzehn Grad nach links, wechseln wir zu Plan B“. Und die Sicherheitsgrenze: die Windstärke, ab der man einläuft. Nach der Wettfahrt füllt man das Wetterheft aus: was vorhergesagt war, was geschah, den gespielten Plan und was man anders machen würde. Eine Regatta ohne Heft lehrt nichts; mit zwanzig Heften kennt man sein Revier besser als jedes Modell."],
            "q": "Sie sind an der Startlinie. Der Wind oszilliert zehn Grad um 230°, alle sieben Minuten. Er ist gerade auf 240° gegangen, und der mittlere Wind am Morgen lag bei 230°. Was tun Sie zuerst, und wann entscheiden Sie, den Plan zu wechseln?",
            "a": "Man vergleicht mit dem Mittelwert: 240° sind zehn Grad nach rechts, also das Ende einer Oszillation, keine Drehung. Deshalb gibt man Plan A nicht auf. Das Signal zum Umdenken steht vorher fest: Bleibt der Wind länger als zehn Minuten auf 240°, ohne Richtung 230° zurückzukehren, ist es keine Oszillation mehr, sondern eine anhaltende Drehung, und man wechselt zu Plan B, indem man auf die Seite geht, von der der Wind dreht.",
        },
        "balisage": {
            "t": "Betonnung und Lichter",
            "p": ["Die Betonnung führt und warnt vor Gefahren. In Europa gilt das IALA-System, Region A. Seitenzeichen säumen eine Fahrrinne; sie werden in der Betonnungsrichtung beschrieben, beim Einlaufen vom Meer in einen Hafen.",
                  "Backbordtonne: rot, zylindrisch (an Backbord gelassen). Steuerbordtonne: grün, kegelförmig (an Steuerbord gelassen). Beim Einlaufen sieht man Rot links und Grün rechts; beim Auslaufen umgekehrt.",
                  "Ein Kardinalzeichen trägt den Namen der Seite, auf der das sichere Wasser liegt: ein Nord-Kardinalzeichen passiert man nördlich. Nord: schwarz oben, gelb unten; Süd: gelb oben, schwarz unten; Ost: schwarz-gelb-schwarz; West: gelb-schwarz-gelb.",
                  "Eine schwarze {bouee|Tonne} mit roten Bändern bezeichnet eine Einzelgefahr (weiträumig meiden); eine Tonne mit senkrechten roten und weißen Streifen sicheres Wasser; ein gelbes Zeichen ein Sondergebiet.",
                  "Nachts führt eine Segelyacht unter Segeln ein rotes Licht an Backbord, ein grünes an Steuerbord und ein weißes am Heck; ist sie kürzer als 20 Meter, darf sie diese in einer einzigen Dreifarbenlaterne im Masttopp vereinen. Sobald sie mit Motor fährt, auch bei gesetzten Segeln, führt sie die Lichter eines Maschinenfahrzeugs: Die Dreifarbenlaterne ist aus, sie zeigt Seitenlichter, Hecklicht und ein „Topplicht“, ein nach vorn scheinendes weißes Licht (Sektor von 225°), das nicht unbedingt ganz oben am Mast sitzt. Unter 12 Metern darf ein weißes Rundumlicht das Topplicht und das Hecklicht ersetzen; die Seitenlichter bleiben an."],
            "q": "Du läufst vom Meer in den Hafen ein und siehst eine rote zylindrische Tonne. An welcher Seite lässt du sie?",
            "a": "An Backbord (Rot links beim Einlaufen).",
        },
        "abordage": {
            "t": "Kollisionen auf See vermeiden (KVR / COLREG)",
            "p": ["Die KVR (englisch COLREG) sind die internationalen Regeln von 1972 zur Verhütung von Zusammenstößen auf See. Sie gelten für alle Fahrzeuge, Segelboote eingeschlossen; während einer Wettfahrt regeln die Wettsegelbestimmungen das Verhältnis der Teilnehmer untereinander (Kapitel 9 bis 11).",
                  "Drei Pflichten gehen jeder Vorfahrtsregel voraus: Ausguck halten (Regel 5), Kollisionsgefahr erkennen — ändert sich die Peilung eines sich nähernden Fahrzeugs nicht, besteht sie (Regel 7) — und früh und entschlossen handeln (Regel 8).",
                  "Merke zwei Rollen: Das ausweichpflichtige Fahrzeug manövriert früh und deutlich; das andere behält Kurs und Geschwindigkeit bei, solange das erste handelt.",
                  "Kurz, unter Segeln: Wind von verschiedenen Seiten, weicht das mit Wind von Backbord aus; von derselben Seite, das Luvboot; wer überholt, weicht aus; ein Motorboot weicht einem Segelboot aus."],
            "q": "Zwei Segelboote kreuzen sich auf See, außerhalb einer Wettfahrt. Das erste hat den Wind von Steuerbord, das zweite von Backbord. Welches weicht aus, nach welcher Regel?",
            "a": "Das mit Wind von Backbord weicht aus (COLREG 12 a) i)).",
        },
        "depart": {
            "t": "Wettfahrt: Start und Kurs",
            "p": ["Eine Wettfahrt wird vom {comite-de-course|Wettfahrtausschuss} ausgerichtet, der von seinem {bateau-comite|Startschiff} die {ligne-de-depart|Startlinie} legt: der Raum zwischen Startschiff und einer {marque-de-depart|Startmarke}. Vor dem {signal-de-depart|Startsignal} bleibt man auf der Vorstartseite der Linie.",
                  "Ist beim Signal ein Teil des Rumpfes eines Bootes auf der Kursseite der Linie, ist das ein {faux-depart|Fehlstart}: es muss zurück und neu starten. Kann der Ausschuss die Boote nicht erkennen, kann er einen {rappel-general|Allgemeinen Rückruf} signalisieren. Achtung: Unter Flagge U oder schwarzer Flagge (RRS 30.3 und 30.4) gibt es keinen Einzelrückruf; ein Boot, das in der letzten Minute mit einem Teil seines Rumpfes im Dreieck aus den Enden der Linie und der ersten Bahnmarke identifiziert wird, wird ohne Anhörung disqualifiziert, und Zurücksegeln ändert daran nichts. Wird der Start wiederholt, entfällt diese Disqualifikation unter Flagge U, nicht aber unter schwarzer Flagge.",
                  "Der {parcours|Kurs}, in den Segelanweisungen beschrieben, verläuft meist: Start, Kreuz zur {bouee-au-vent|Luvtonne}, Vorwindstrecke zur {bouee-sous-le-vent|Leetonne} oder einem {porte|Tor}, manchmal mehrere Runden, dann {arrivee|Ziel} an der {ligne-d-arrivee|Ziellinie}."],
            "q": "Bei deinem Start setzt der Ausschuss die Flagge X mit einem Ton. Was bedeutet das für dich, und was tust du?",
            "a": "Es ist ein Einzelrückruf (RRS 29): mindestens ein Boot muss zurück, nicht unbedingt deines. Er betrifft dich, wenn beim Signal ein Teil deines Rumpfes auf der Kursseite war oder wenn du noch Regel 30.1 (Flagge I) erfüllen musst. Dann segelst du zurück, bis dein Rumpf vollständig auf der Vorstartseite ist (über eine Verlängerung der Linie, wenn Regel 30.1 gilt), und kreuzt danach die Linie; bis dahin bist du nicht gestartet.",
        },
        "priorites": {
            "t": "Wettfahrt: die Vorfahrt",
            "p": ["In der Wettfahrt sagt Teil 2 der {regles-de-course|Wettsegelbestimmungen}, wer wem ausweichen muss. Zwei Begriffe genügen: der Bug (Kapitel 2) und die Überlappung. Ein Boot ist „achtern frei“ von einem anderen, wenn sein Rumpf ganz hinter einer Querlinie durch den hintersten Punkt des anderen liegt; sonst überlappen die Boote.",
                  "Die Regeln liest man der Reihe nach: entgegengesetzte Bugs (10); gleicher Bug, überlappend (11) oder nicht überlappend (12). Das Wenden (13) kommt zuerst. Die Regeln 14 bis 17 begrenzen die Rechte der Regeln 10 bis 13.",
                  "Ein Boot mit {priorite|Wegerecht} darf seinen Kurs halten, ihn aber nicht ändern, ohne dem anderen Raum zum Ausweichen zu geben. Glaubt man, eine Regel sei verletzt worden, kann man das melden: das ist der {protestation|Protest}."],
            "q": "A ist auf Steuerbordbug, B auf Backbordbug; die Kurse laufen zusammen. B sieht, dass A den Kurs nicht ändert. Wer weicht aus, nach welcher Regel? Was muss A tun, wenn er sieht, dass B nicht ausweicht?",
            "a": "B weicht aus (RRS 10). A muss trotz Wegerecht den Kontakt vermeiden, sobald klar ist, dass B nicht ausweicht (RRS 14).",
        },
        "marques": {
            "t": "Wettfahrt: Marken, Hindernisse und Strafen",
            "p": ["An den Marken wird es eng. Die Zone ist der Kreis von drei Rumpflängen um die Marke. Müssen zwei Boote die Marke auf derselben Seite lassen und ist eines in der Zone, gilt Regel 18.",
                  "Raum an der Tonne ist der Raum, bis zur Marke zu segeln und sie dann auf der vorgeschriebenen Seite zu runden. Hindernisse (ein Fels, ein ankerndes Boot …) haben eigene Regeln (19 und 20).",
                  "Ein Boot, das eine Regel verletzt zu haben glaubt, kann sich auf dem Wasser sofort entlasten: es führt eine {penalite|Strafe} von zwei {tour-de-penalite|Drehungen} aus (nur eine bei Regel 31). Sonst kann das andere Boot protestieren, und ein {jury|Schiedsgericht} entscheidet nach der Wettfahrt.",
                  "Welche Regel auch gilt, Sportlichkeit geht vor: man gewinnt nicht durch Betrug."],
            "q": "Zwei überlappende Boote erreichen eine Marke, die an Backbord zu lassen ist; A ist innen, B außen, und eines ist in der Zone. Wer muss Raum an der Tonne geben?",
            "a": "B, das äußere Boot, gibt A, dem inneren, Raum an der Tonne (RRS 18).",
        },
        "securite": {
            "t": "Sicherheit auf See",
            "p": ["Vor dem Auslaufen: den {bulletin-meteo|Wetterbericht} lesen, die Ausrüstung prüfen, jemandem die geplante Rückkehrzeit nennen. An Bord hat jeder eine passende Rettungsweste, die getragen wird, sobald die Bedingungen es verlangen.",
                  "Drei Stufen des UKW-Anrufs, auf Kanal 16 (Notruf-Hörwache): MAYDAY (dreimal gesagt) bei ernster und unmittelbarer Gefahr; PAN PAN bei Dringlichkeit ohne unmittelbare Gefahr; SÉCURITÉ bei einer Navigations- oder Wetterwarnung.",
                  "In Frankreich wird die Seenotrettung von den CROSS koordiniert, erreichbar auf Kanal 16 oder vom Mobiltelefon unter 196.",
                  "{homme-a-la-mer|Mann über Bord}: „Mann über Bord“ rufen, ihm einen Rettungsring zuwerfen, eine Person bestimmen, die ihn nie aus den Augen verliert, dann Alarm schlagen. Es gibt mehrere Bergemethoden: lerne eine praktisch, mit einem Ausbilder."],
            "q": "Wann benutzt man MAYDAY, und wann PAN PAN?",
            "a": "MAYDAY: ernste und unmittelbare Gefahr für eine Person oder das Boot. PAN PAN: Dringlichkeit ohne unmittelbare Gefahr, zum Beispiel eine Panne, die man im Griff hat.",
        },
    },
    "revision": [
        ("Du fährst Kurs 270° (West) bei Nordwind. Welcher Kurs zum Wind, welcher Bug?", "Nord liegt rechts von dir: der Wind kommt von Steuerbord, senkrecht — Halbwind, Steuerbordbug."),
        ("Der Tidenhub beträgt 8 m. Wie viel steigt das Wasser in der dritten Flutstunde?", "3/12 von 8 m = 2 m."),
        ("Zwei Segelboote sind auf demselben Bug; A liegt in Luv von B. Wer weicht aus, auf See außerhalb einer Wettfahrt und dann in der Wettfahrt?", "A, in beiden Fällen: COLREG 12 a) ii) auf See, RRS 11 in der Wettfahrt (überlappende Boote)."),
        ("Welches Seitenzeichen lässt man beim Einlaufen an Steuerbord? Und was sagt man per UKW bei ernster und unmittelbarer Gefahr?", "Das grüne, kegelförmige. „MAYDAY“, dreimal, auf Kanal 16."),
    ],
}

# ── Rendu ──────────────────────────────────────────────────────────────────────────────────────────────
CSS = """

# Exercice du simulateur (24/11/2026), posé dans le chapitre des priorités. Le dessin vient de la
# page `simulateur.html` : ici il prend la largeur de la colonne du cours, sur le fond de la page.
.exo-sim{margin:1.6rem 0 .4rem;padding:1rem;border:1px solid rgba(226,58,62,.35);border-radius:.5rem;
 background:rgba(10,26,43,.55)}
.exo-sim .entete-sc{display:flex;justify-content:space-between;align-items:center;margin-bottom:.5rem;
 font-size:.82rem;letter-spacing:.04em;text-transform:uppercase;color:#9db2c6}
.exo-sim .badge{padding:.1rem .5rem;border:1px solid rgba(157,178,198,.5);border-radius:1rem}
.exo-sim #sim-scene,.exo-sim [id$="-scene"]{width:100%;max-width:34rem;margin:0 auto}
.exo-sim svg{width:100%;height:auto;display:block}
.exo-sim #sim-panneau,.exo-sim [id$="-panneau"]{max-width:34rem;margin:.6rem auto 0}
.exo-sim .q{font-weight:600;margin:.9rem 0 .5rem}
.exo-sim .rep{display:flex;gap:.5rem;flex-wrap:wrap}
.exo-sim .rep button,.exo-sim .nav button{font:inherit;padding:.5rem .9rem;border-radius:.35rem;
 border:1px solid rgba(238,243,247,.35);background:transparent;color:inherit;cursor:pointer}
.exo-sim .rep button:hover,.exo-sim .nav button:hover{border-color:#e23a3e}
.exo-sim .corr{margin-top:.7rem;padding:.6rem .8rem;border-left:3px solid #7ed6d6;background:rgba(126,214,214,.08)}
.exo-sim .nav{display:flex;gap:.5rem;flex-wrap:wrap;align-items:center;margin-top:.8rem}
.exo-sim .score{margin-left:auto;font-size:.9rem;color:#9db2c6}
.exo-sim .pied{font-size:.78rem;color:#9db2c6;margin-top:.8rem}
body{margin:0;background:#071c31;color:#eef3f7;font-family:ui-sans-serif,system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;line-height:1.6;-webkit-font-smoothing:antialiased}
:root{--panneau:#0f2438;--ivoire:#eef3f7;--gris:#9db2c6;--rouge:#e23a3e}
.page{max-width:48rem;margin:0 auto;padding:2rem 1.4rem 5rem}
h1{font-size:2rem;margin:1rem 0 .4rem}
h2{font-size:1.2rem;margin:0 0 .6rem}
h3{font-size:.8rem;letter-spacing:.12em;text-transform:uppercase;color:var(--gris);margin:1.1rem 0 .4rem;font-weight:600}
.intro,.note,.rev-intro{color:var(--gris)}
.sommaire{background:var(--panneau);border-left:3px solid var(--rouge);padding:1rem 1.2rem;margin:1.4rem 0;border-radius:3px}
.sommaire ol{margin:.4rem 0 0;padding-left:1.4rem}
.sommaire li{margin:.15rem 0}
.chap{background:var(--panneau);border-left:3px solid var(--rouge);padding:1rem 1.2rem;margin:1.6rem 0;border-radius:3px;scroll-margin-top:4.5rem}
.chap .no{display:inline-block;min-width:1.8rem;color:var(--rouge);font-weight:700}
.chap p{margin:.5rem 0}
.regles ul{list-style:none;margin:0;padding:0}
.regles li{margin:.45rem 0}
a.regle,span.regle{display:inline-block;font-size:.74rem;letter-spacing:.05em;color:var(--ivoire);border:1px solid #27425b;border-radius:3px;padding:0 .4rem;margin-right:.3rem;white-space:nowrap;text-decoration:none}
a.regle:hover{border-color:var(--rouge)}
.exo{border-top:1px dashed #27425b;margin-top:1rem}
.encart-stage{border-left:3px solid var(--rouge);background:rgba(255,255,255,.03);padding:.8rem 1rem;margin:1.4rem 0}
.encart-stage h3{margin:.1rem 0 .4rem;font-size:1rem}
.encart-stage p{margin:.3rem 0}
a.cta-stage{display:inline-block;border:1px solid var(--rouge);border-radius:4px;padding:.35rem .8rem;
 text-decoration:none;font-size:.9rem}
details{margin:.4rem 0}
summary{cursor:pointer;color:var(--gris)}
a.haut-lien{font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;color:var(--gris);text-decoration:none}
.chap a:not(.regle):not(.haut-lien),.sommaire a{color:var(--ivoire);text-decoration:underline;text-decoration-color:#27425b;text-underline-offset:3px}
.note{font-size:.85rem;margin-top:2rem}
.note a{color:var(--ivoire)}
.schemas{margin-top:.6rem}
"""

# L'entrée en carrés : le composant (.cases/.case) vient de site_blocks.CASES_CSS ; ici, seulement l'ajustement
# à la colonne du cours (48 rem, déjà rembourrée) et le lien en petites capitales espacées.
CSS_ENTREE = """
.entree{margin:1.6rem 0}
.entree .famille{margin:1.2rem 0 0}
.entree h3{margin:0 0 .15rem}
.entree .sous-fam{margin:0 0 .6rem;color:var(--gris);font-size:.9rem}
.entree .cases{max-width:none;padding:0}
.entree a.case{text-decoration:none}
.entree .case .v{margin-top:auto;padding-top:.3rem;font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
@media (min-width:761px){.entree .cases{grid-template-columns:repeat(2,1fr)}}
@media (min-width:1000px){.entree .cases{grid-template-columns:repeat(3,1fr)}}
.sommaire details{margin:0}
.sommaire summary{color:var(--ivoire);font-weight:600}
"""

JS = """
(function(){
  var L=__LANGUES__;
  function auto(){var l=(typeof window.smLangue==="function")?window.smLangue():"en";if(l==="bzh")l="fr";return L.indexOf(l)>=0?l:"en"}
  var s=null,a=true;
  try{s=localStorage.getItem("sm-langue")}catch(e){}
  if(L.indexOf(s)>=0){a=false}else{s=auto()}
  function set(l,saved){
    document.documentElement.lang=l;
    [].forEach.call(document.querySelectorAll("[data-l]"),function(e){e.hidden=e.getAttribute("data-l")!==l});
    [].forEach.call(document.querySelectorAll("#langues button"),function(b){
      var d=b.getAttribute("data-lang");
      b.setAttribute("aria-pressed",saved?(d===l):(d==="auto"))});
  }
  [].forEach.call(document.querySelectorAll("#langues button"),function(b){
    b.addEventListener("click",function(){
      var d=b.getAttribute("data-lang");
      if(d==="auto"){try{localStorage.removeItem("sm-langue")}catch(e){} set(auto(),false)}
      else{try{localStorage.setItem("sm-langue",d)}catch(e){} set(d,true)}
    });
  });
  set(s,!a);
  if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t&&!t.closest("[hidden]")){t.scrollIntoView()}}
})();
"""

# Les trois chapitres des pavillons : leurs textes vivent dans `pavillons_cours.py`, avec les données.
import pavillons_cours  # noqa: E402

pavillons_cours.CHAPITRE_PAVILLONS = [c["id"] for c in CHAPITRES].index("pavillons") + 1
pavillons_cours.poser_textes(TEXTES)

# Les cours neufs (tâche 68) : chapitres ajoutés À LA FIN de CHAPITRES, les ancres existantes ne bougent pas.
import cours_neufs  # noqa: E402

cours_neufs.poser(CHAPITRES, TEXTES)

# Tâche 26 (01/12/2026), famille « Commencer » : nœuds, vie à bord, premières manœuvres (même règle d'ajout).
import cours_commencer  # noqa: E402

cours_commencer.poser(CHAPITRES, TEXTES, COURS)

_LEX = re.compile(r"\{([a-z0-9-]+)\|([^}]+)\}")
_donnees_regles = None


def _e(s: str) -> str:
    return _html.escape(s, quote=False)


def _txt(s: str) -> str:
    """Échappe le texte, pose les liens lexique ({id|mot}) et les pavillons ({pav:id}, « pavillon A »)."""
    s = pavillons_cours.baliser(s)
    s = _LEX.sub(lambda m: f'<a href="lexique.html#{m.group(1)}">{m.group(2)}</a>', _e(s))
    return pavillons_cours.rendre(s)


def _brut(s: str) -> str:
    """Texte sans balisage lexique (titres, attributs)."""
    return _LEX.sub(lambda m: m.group(2), s)


def verifier() -> None:
    """Le plan et les six langues doivent se correspondre exactement : sinon la page ne se construit pas."""
    ids = [c["id"] for c in CHAPITRES]
    cles = {k for c in CHAPITRES for k in c["regles"]}
    for k in cles:
        genre, num = k.split(":")
        if genre == "rrs" and num not in RRS_T:
            raise ValueError(f"intitulé RRS manquant : {num}")
        if genre == "col" and num not in COL_T:
            raise ValueError(f"intitulé COLREG manquant : {num}")
    for lang in LANGUES:
        t = TEXTES[lang]
        manque = [i for i in ids if i not in t["ch"]] + [f"regle {k}" for k in cles if k not in t["regles_texte"]]
        if manque:
            raise ValueError(f"{lang} : incomplet ({manque})")
        if len(t["ch"]) != len(ids):
            raise ValueError(f"{lang} : {len(t['ch'])} chapitres pour {len(ids)} au plan")
        for c in COURS:
            if c["famille"] not in {f["id"] for f in FAMILLES} or c["icone"] not in ICONES:
                raise ValueError(f"COURS/{c['id']} : famille ou icône inconnue")
            if c["ancre"] != "revision" and c["ancre"] not in ids:
                raise ValueError(f"COURS/{c['id']} : ancre {c['ancre']} absente de CHAPITRES")
            if not c["d"].get(lang) or (c["t"] is not None and not c["t"].get(lang)):
                raise ValueError(f"COURS/{c['id']} : texte {lang} vide")
        if len(t["revision"]) != 4:
            raise ValueError(f"{lang} : {len(t['revision'])} questions de révision au lieu de 4")
        for i in ids:
            c = t["ch"][i]
            if not (c.get("t") and c.get("p") and c.get("q") and c.get("a")):
                raise ValueError(f"{lang}/{i} : champ vide")


def _regles_json() -> dict:
    global _donnees_regles
    if _donnees_regles is None:
        import regles_page
        _donnees_regles = {r["cle"]: r for r in regles_page.charger()["regles"] if r.get("schema")}
    return _donnees_regles


def _schemas(cles: list, lang: str) -> str:
    """Les schémas viennent de regles.json (une seule source), rendus par regles_page.schema_statique()."""
    import regles_page
    sortie = []
    for cle in cles:
        r = _regles_json().get(cle)
        if r:
            sortie.append(regles_page.schema_statique(r, lang))
    return f'<div class="schemas">{"".join(sortie)}</div>' if sortie else ""


def _css_schemas() -> str:
    import regles_page
    css = regles_page.CSS
    try:
        i = css.index(".regle .schema{")
        j = css.index(".sc .sc-fant")
        j = css.index("\n", j)
        return css[i:j]
    except ValueError:
        return ""


def _lib_regle(k: str, lang: str) -> tuple[str, str, str]:
    """(libellé, intitulé exact, lien ou '') pour une clé 'rrs:10' / 'col:13'."""
    genre, num = k.split(":")
    if genre == "rrs":
        return (f"RRS {RRS_LIB.get(num, num)}", RRS_T[num][LANGUES.index(lang)], f"regles-de-course.html#r{num}")
    return (f"COLREG {COL_LIB.get(num, num)}", COL_T[num], "")


# ── L'encart qui mène aux stages, posé dans chaque chapitre ───────────────────────────────────────────
# Un seul endroit pour les six langues : le texte ne se réécrit pas dans les 17 chapitres. Il ne promet pas
# un prix (« à partir de ») et ne cite aucun chiffre, parce que le nombre d'offres change chaque semaine.
ENCART_STAGE = {
    "fr": ("Passer de la théorie au bateau",
           "Une journée sur l'eau apprend plus qu'un chapitre entier. Les stages dont l'école publie le prix "
           "sont comparés ici, classés par prix au jour.",
           "Voir les stages comparés"),
    "en": ("From theory to the boat",
           "One day on the water teaches more than a whole chapter. Courses whose school publishes the price "
           "are compared here, sorted by price per day.",
           "See the compared courses"),
    "it": ("Dalla teoria alla barca",
           "Una giornata in acqua insegna più di un capitolo intero. I corsi il cui prezzo è pubblicato dalla "
           "scuola sono confrontati qui, ordinati per prezzo al giorno.",
           "Vedi i corsi confrontati"),
    "es": ("De la teoría al barco",
           "Un día en el agua enseña más que un capítulo entero. Los cursos cuyo precio publica la escuela se "
           "comparan aquí, ordenados por precio por día.",
           "Ver los cursos comparados"),
    "pt": ("Da teoria ao barco",
           "Um dia na água ensina mais do que um capítulo inteiro. Os cursos cujo preço é publicado pela "
           "escola são comparados aqui, ordenados por preço por dia.",
           "Ver os cursos comparados"),
    "de": ("Von der Theorie aufs Boot",
           "Ein Tag auf dem Wasser lehrt mehr als ein ganzes Kapitel. Kurse, deren Preis die Schule "
           "veröffentlicht, werden hier nach Preis pro Tag verglichen.",
           "Verglichene Kurse ansehen"),
}


def _encart_stage(lang: str) -> str:
    """Le passage du cours vers les stages : un lien interne, posé après chaque exercice."""
    t, corps, cta = ENCART_STAGE.get(lang, ENCART_STAGE["fr"])
    return (f'<aside class="encart-stage"><h3>{_e(t)}</h3><p>{_e(corps)}</p>'
            f'<p><a class="cta-stage" href="comparatif-stages.html">{_e(cta)}</a></p></aside>')


# ── L'HORLOGE DU DÉPART (tâche 88, forme D validée par Nicolas le 02/12/2026) ───────────────────────────────────
# Peau D5 de la maquette d5-d (ivoire, bleu #1c46ff, panneau blanc, titres 800). C'est une DÉMONSTRATION : une horloge
# vivante afficherait 0:00 pour toujours dans un cours. Le cadran reste donc figé sur 5:00 ; le bouton « Rejouer la
# séquence » (créé affiché par le script, caché sans lui) le remet à 5:00 puis l'avance repère par repère
# (5:00 → 4:00 → 1:00 → 0:00) et s'arrête à 0:00. Sans JavaScript : cadran à 5:00 et les quatre repères écrits en liste.
HORLOGE = {
    "fr": {"t": "Les cinq minutes, à l'horloge", "dans": "départ dans", "bouton": "Rejouer la séquence",
           "legende": "Le bleu, c'est le temps déjà passé ; la ligne blanche, c'est maintenant ; la dernière minute est en gris plus soutenu.",
           "demo": "Démonstration : le cadran ne tourne pas seul. Il attend sur 5:00 ; le bouton l'avance repère par repère jusqu'à 0:00.",
           "aria": "Cadran du départ, figé sur 5:00"},
    "en": {"t": "The five minutes, on the clock", "dans": "start in", "bouton": "Replay the sequence",
           "legende": "Blue is the time already gone; the white line is now; the last minute is the darker grey.",
           "demo": "Demonstration: the dial does not run by itself. It waits at 5:00; the button moves it on mark by mark to 0:00.",
           "aria": "Start dial, fixed at 5:00"},
    "de": {"t": "Die fünf Minuten auf der Uhr", "dans": "Start in", "bouton": "Ablauf wiederholen",
           "legende": "Blau ist die schon verstrichene Zeit; die weiße Linie ist jetzt; die letzte Minute ist das dunklere Grau.",
           "demo": "Vorführung: Die Uhr läuft nicht von selbst. Sie wartet bei 5:00; die Taste rückt sie Marke für Marke bis 0:00 vor.",
           "aria": "Startuhr, fest auf 5:00"},
    "it": {"t": "I cinque minuti, sull'orologio", "dans": "partenza tra", "bouton": "Riproduci la sequenza",
           "legende": "L'azzurro è il tempo già passato; la linea bianca è adesso; l'ultimo minuto è il grigio più scuro.",
           "demo": "Dimostrazione: il quadrante non gira da solo. Aspetta su 5:00; il pulsante lo fa avanzare segno per segno fino a 0:00.",
           "aria": "Quadrante della partenza, fermo su 5:00"},
    "es": {"t": "Los cinco minutos, en el reloj", "dans": "salida en", "bouton": "Repetir la secuencia",
           "legende": "El azul es el tiempo ya pasado; la línea blanca es ahora; el último minuto es el gris más intenso.",
           "demo": "Demostración: la esfera no gira sola. Espera en 5:00; el botón la hace avanzar marca por marca hasta 0:00.",
           "aria": "Esfera de la salida, fija en 5:00"},
    "pt": {"t": "Os cinco minutos, no relógio", "dans": "partida em", "bouton": "Repetir a sequência",
           "legende": "O azul é o tempo já passado; a linha branca é agora; o último minuto é o cinzento mais escuro.",
           "demo": "Demonstração: o mostrador não gira sozinho. Espera em 5:00; o botão avança-o marca a marca até 0:00.",
           "aria": "Mostrador da partida, parado em 5:00"},
}

CSS_HORLOGE = """
@property --a{syntax:'<angle>';inherits:true;initial-value:0deg}
.hcours{--bleu:#1c46ff;--encre:#0b1220;--gris:#475067;--trait:#dde2ee;background:#fff;color:var(--encre);border:1px solid var(--trait);border-radius:10px;padding:1.2rem 1.4rem 1.4rem;margin:1.4rem 0}
.hcours h3{font-size:1.05rem;font-weight:800;letter-spacing:-.01em;margin:0 0 1.6rem;color:var(--encre);text-transform:none}
.hcours .hwrap{display:flex;flex-wrap:wrap;gap:3rem;align-items:center;padding:0 2.5rem}
.hcours .cadran{--a:0deg;position:relative;flex:none;width:min(17rem,64vw);aspect-ratio:1;border-radius:50%;
  background:conic-gradient(from 0deg,#1c46ff 0 var(--a),#dfe6ff var(--a) 288deg,#c9d4ff 288deg 360deg);
  transition:--a .9s ease-in-out}
.hcours .rep{position:absolute;inset:-2.2rem;display:flex;justify-content:center;align-items:flex-start;pointer-events:none}
.hcours .rep>span{font-size:.74rem;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--encre)}
.hcours .marque{position:absolute;inset:0;transform:rotate(var(--a))}
.hcours .marque::before{content:"";position:absolute;left:50%;top:0;width:5px;height:3rem;background:#fff;transform:translateX(-50%);box-shadow:0 0 0 1px rgba(11,18,32,.12)}
.hcours .centre{position:absolute;inset:3rem;background:#fff;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.25rem;box-shadow:0 2px 18px rgba(11,18,32,.08);text-align:center}
.hcours .grand{font-size:2.3rem;font-weight:800;font-variant-numeric:tabular-nums;letter-spacing:-.03em;line-height:1}
.hcours .petit,.hcours .petit2{font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;color:#8a93ab}
.hcours .petit2{color:var(--bleu);font-weight:800}
.hcours .droite{flex:1 1 15rem;min-width:0}
.hcours .reperes{list-style:none;margin:0;padding:0}
.hcours .reperes li{display:grid;grid-template-columns:3rem 1fr;gap:.7rem;padding:.5rem 0;border-bottom:1px solid var(--trait);font-size:.9rem;color:var(--gris)}
.hcours .reperes li:last-child{border-bottom:0}
.hcours .reperes b{font-variant-numeric:tabular-nums;font-weight:800;color:var(--encre)}
.hcours .reperes li:last-child b{color:var(--bleu)}
.hcours .reperes i{font-style:normal;font-weight:800;color:var(--encre)}
.hcours .legende,.hcours .demo{font-size:.8rem;color:#6d7794;margin:.8rem 0 0}
.hcours .rejouer{margin-top:.9rem;background:var(--bleu);color:#fff;border:0;border-radius:999px;padding:.55rem 1.1rem;font:inherit;font-size:.84rem;font-weight:800;cursor:pointer}
.hcours .rejouer:focus-visible{outline:3px solid #9db4ff;outline-offset:2px}
@media(prefers-reduced-motion:reduce){.hcours .cadran{transition:none}}
@media(max-width:34rem){.hcours .hwrap{padding:0 1.6rem;gap:2.4rem}}
"""

JS_HORLOGE = r"""
(function(){
  var T = [300, 240, 60, 0], PAS = 1400;
  Array.prototype.forEach.call(document.querySelectorAll('.hcours'), function(h){
    var cad = h.querySelector('.cadran'), gr = h.querySelector('.grand'), nom = h.querySelector('.petit2'),
        btn = h.querySelector('.rejouer'), noms = JSON.parse(h.getAttribute('data-noms')), tm = null;
    function aff(i){
      var t = T[i];
      gr.textContent = Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2);
      cad.style.setProperty('--a', (360 * (300 - t) / 300) + 'deg');
      nom.textContent = noms[i];
      h.setAttribute('data-etape', i);
    }
    function rejouer(){
      clearTimeout(tm);
      aff(0);
      var i = 0;
      (function suite(){ tm = setTimeout(function(){ i++; aff(i); if(i < 3) suite(); }, PAS); })();
    }
    btn.hidden = false;
    btn.addEventListener('click', rejouer);
  });
})();
"""


def _horloge(lang: str) -> str:
    import cas_page  # noqa: PLC0415  (les noms des quatre repères : une seule source, la page des cas de régate)
    h = HORLOGE[lang]
    et = cas_page.UI[lang]["etapes"]
    reps = "".join(f'<div class="rep" style="transform:rotate({a}deg)"><span style="transform:rotate({-a}deg)">{m}</span></div>'
                   for m, a in (("5:00", -13), ("4:00", 72), ("1:00", 288), ("0:00", 13)))
    liste = "".join(f"<li><b>{_e(m)}</b><span><i>{_e(n)}</i> — {_e(d)}</span></li>" for m, n, d in et)
    noms = _html.escape(json.dumps([n for _, n, _ in et], ensure_ascii=False), quote=True)
    return (f'<div class="hcours" id="horloge-{lang}" data-noms="{noms}"><h3>{_e(h["t"])}</h3>'
            f'<div class="hwrap"><div class="cadran" role="img" aria-label="{_e(h["aria"])}">{reps}<div class="marque"></div>'
            f'<div class="centre"><span class="petit">{_e(h["dans"])}</span><div class="grand">5:00</div>'
            f'<span class="petit2">{_e(et[0][1])}</span></div></div>'
            f'<div class="droite"><ol class="reperes">{liste}</ol><p class="legende">{_e(h["legende"])}</p>'
            f'<p class="demo">{_e(h["demo"])}</p>'
            f'<button type="button" class="rejouer" hidden>{_e(h["bouton"])}</button></div></div></div>')


def _chapitre(n: int, ch: dict, lang: str) -> str:
    t = TEXTES[lang]
    c = t["ch"][ch["id"]]
    corps = "".join(f'<p id="p-{ch["id"]}-{lang}-{i}">{_txt(p)}</p>' for i, p in enumerate(c["p"], 1))
    horloge = _horloge(lang) if ch["id"] == "depart" else ""
    regles = ""
    if ch["regles"]:
        items = []
        for k in ch["regles"]:
            lib, titre, lien = _lib_regle(k, lang)
            puce = (f'<a class="regle" href="{lien}">{_e(lib)}</a>' if lien else f'<span class="regle">{_e(lib)}</span>')
            items.append(f'<li>{puce}<b>{_e(titre)}</b> — {_txt(t["regles_texte"][k])}</li>')
        regles = f'<div class="regles"><h3>{_e(t["regles"])}</h3><ul>{"".join(items)}</ul></div>'
    schemas = _schemas(ch["schemas"], lang) if ch["schemas"] else ""
    pav = pavillons_cours.bloc(ch["id"], lang) if ch.get("pavillons") or ch.get("signaux") or ch.get("vhf") else ""
    # L'exercice du simulateur, dans la langue du cours : 50 situations, dessinées ici même.
    simu = ""
    if ch.get("a_simulateur"):
        try:
            import simulateur_exercice  # noqa: PLC0415
            simu = simulateur_exercice.exercice(f"sim-{lang}")
        except Exception as e:  # noqa: BLE001
            print(f"simulateur non posé dans le cours ({lang}) : {e}")
    exo = (f'<div class="exo"><h3>{_e(t["exo"])}</h3><p>{_txt(c["q"])}</p>'
           f'<details><summary>{_e(t["corr"])}</summary><p>{_txt(c["a"])}</p></details></div>')
    return (f'<section class="chap" id="ch{n}-{lang}"><h2><span class="no">{n}</span>{_e(_brut(c["t"]))}</h2>'
            f'{corps}{horloge}{pav}{regles}{schemas}{simu}{exo}{_encart_stage(lang)}'
            f'<p><a class="haut-lien" href="#sommaire-{lang}">{_e(t["haut"])}</a></p></section>')


def _ancre(cours: dict, lang: str) -> str:
    """#chN-<langue> (N = rang du chapitre dans CHAPITRES) ; #revision-<langue> pour la révision."""
    if cours["ancre"] == "revision":
        return f"revision-{lang}"
    ids = [c["id"] for c in CHAPITRES]
    return f"ch{ids.index(cours['ancre']) + 1}-{lang}"


def _titre_cours(cours: dict, lang: str) -> str:
    if cours["t"]:
        return cours["t"][lang]
    t = TEXTES[lang]
    return _brut(t["rev"] if cours["ancre"] == "revision" else t["ch"][cours["ancre"]]["t"])


def _carre(cours: dict, lang: str) -> str:
    svg = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" '
           'stroke-linecap="round" stroke-linejoin="round">' + ICONES[cours["icone"]] + "</svg>")
    return (f'<a class="case" href="#{_ancre(cours, lang)}">{svg}<b>{_e(_titre_cours(cours, lang))}</b>'
            f'<span class="l">{_e(cours["d"][lang])}</span><span class="v">{_e(ENTREE["lire"][lang])}</span></a>')


def _entree(lang: str) -> str:
    """L'entrée de la page : un <h2>, puis quatre familles (<h3> + sous-titre + grille de carrés).
    Rendu serveur, dans le HTML statique. Un cours qui n'est pas « écrit » n'a pas de carré."""
    blocs = []
    for fam in FAMILLES:
        carres = "".join(_carre(c, lang) for c in COURS if c["famille"] == fam["id"] and c["statut"] == "écrit")
        if not carres:
            continue
        blocs.append(f'<div class="famille"><h3>{_e(fam["t"][lang])}</h3><p class="sous-fam">{_e(fam["s"][lang])}</p>'
                     f'<div class="cases">{carres}</div></div>')
    return (f'<section class="entree" id="entree-{lang}" aria-labelledby="entree-h-{lang}">'
            f'<h2 id="entree-h-{lang}">{_e(ENTREE["h2"][lang])}</h2>{"".join(blocs)}</section>')


def _langue(lang: str) -> str:
    t = TEXTES[lang]
    n = len(CHAPITRES)
    cache = "" if lang == "fr" else " hidden"
    lien = f'<a href="{URL_RRS}" rel="noopener">sailing.org</a>'
    lis = "".join(f'<li><a href="#ch{i}-{lang}">{_e(_brut(t["ch"][c["id"]]["t"]))}</a></li>' for i, c in enumerate(CHAPITRES, 1))
    lis += f'<li><a href="#revision-{lang}">{_e(t["rev"])}</a></li>'
    chapitres = "\n".join(_chapitre(i, c, lang) for i, c in enumerate(CHAPITRES, 1))
    rev = "".join(f"<p><b>{i}.</b> {_txt(q)}</p><details><summary>{_e(t['corr'])}</summary><p>{_txt(a)}</p></details>"
                  for i, (q, a) in enumerate(t["revision"], 1))
    return (f'<div data-l="{lang}"{cache}>\n<h1>{_e(t["h1"])}</h1>\n<p class="intro">{_e(t["intro"].replace("{n}", str(n)))}</p>\n'
            f'{_entree(lang)}\n'
            f'<nav class="sommaire" id="sommaire-{lang}" aria-label="{_e(t["sommaire"].replace("{n}", str(n)))}">'
            f'<details><summary>{_e(ENTREE["sommaire"][lang])}</summary><ol>{lis}</ol></details></nav>\n{chapitres}\n'
            f'<section class="chap" id="revision-{lang}"><h2>{_e(t["rev"])}</h2><p class="rev-intro">{_e(t["rev_intro"])}</p>{rev}'
            f'<p><a class="haut-lien" href="#sommaire-{lang}">{_e(t["haut"])}</a></p></section>\n'
            f'<p class="note">{_e(t["note"]).replace("{lien}", lien)}</p>\n</div>')


def _ld_cours(desc: str) -> str:
    """JSON-LD : fil d'Ariane + Course (nom, description, fournisseur, gratuité, mode en ligne, auteur).
    Audit SEO du 24/11/2026, correction 6 : « courseWorkload » (PT10H dans l'audit) n'est PAS écrit, la durée
    est à faire confirmer par Nicolas. Ni note."""
    import jsonld
    cours = {"@type": "Course", "name": TEXTES["fr"]["titre"], "description": desc, "inLanguage": "fr",
             "url": f"{jsonld.SITE}/cours.html", "provider": {"@id": jsonld.ORG_ID},
             "isAccessibleForFree": True,
             "offers": {"@type": "Offer", "price": 0, "priceCurrency": "EUR", "category": "Free"},
             "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "online"},
             "author": {"@type": "Person", "name": "Nicolas Baudu"}}
    return jsonld.bloc(jsonld.fil("cours.html", TEXTES["fr"]["titre"]), cours, jsonld.organisation())


def page_cours() -> str:
    import regles_page
    import site_blocks  # la barre du site et le menu : un seul endroit
    verifier()
    corps = "\n\n".join(_langue(l) for l in LANGUES)
    n = len(CHAPITRES)
    desc = TEXTES["fr"]["desc"].replace("{n}", str(n))
    # Audit SEO du 24/11/2026, correction 4 : textes de l'audit (le JSON-LD garde la description longue).
    seo_titre = "Cours théorique de voile gratuit | Sailing More"
    seo_desc = ("Apprenez la théorie de la voile gratuitement : allures, réglages, cartes, marées, météo, "
                "balisage, RIPAM et règles de course, avec exercices corrigés.")
    return (f'<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{seo_titre}</title>'
            f'<link rel="canonical" href="https://sailingmore.fr/cours.html">'
            f'{_ld_cours(desc)}'
            f'<meta name="description" content="{_html.escape(seo_desc, quote=True)}">'
            + __import__("jsonld").social("cours.html", seo_titre, seo_desc) +
            f'<style>{site_blocks.ENTETE_CSS}{CSS}{site_blocks.CASES_CSS}{CSS_ENTREE}{pavillons_cours.CSS}{_css_schemas()}{CSS_HORLOGE}</style></head><body>\n'
            f'{site_blocks.entete_site("cours.html", LANGUES)}{regles_page.SPRITE}\n<div class="page">\n{corps}\n</div>\n'
            f'<script>{JS.replace("__LANGUES__", json.dumps(LANGUES))}</script>\n<script>{JS_HORLOGE}</script>\n</body></html>\n')


def ecrire_page(dossier: Path = SITE) -> str:
    """Écrit `cours.html` dans `dossier` — appelé par `accueil_site.sortir_le_site`."""
    dossier.mkdir(parents=True, exist_ok=True)
    if dossier.resolve() == SITE.resolve():
        # Tâche 25 (27/11/2026) : le monolithe (6 langues, 6 h1, > 800 Ko) n'est plus une page publiée. Il est
        # écrit comme matière première (preparation/) puis decoupe_cours.py en tire le sommaire cours.html
        # (1 h1), une page par chapitre et par langue, hreflang réciproque et la table de redirection des
        # ancres. Sans cela, chaque reconstruction écrasait la découpe par le monolithe.
        import subprocess  # noqa: PLC0415
        bak = RACINE / "projets" / "sailingmore" / "preparation" / "cours-monolithe-avant-56.html"
        bak.parent.mkdir(parents=True, exist_ok=True)
        bak.write_text(page_cours(), encoding="utf-8")
        subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "decoupe_cours.py")],
                       cwd=str(RACINE), check=True, stdout=subprocess.DEVNULL)
    else:
        (dossier / "cours.html").write_text(page_cours(), encoding="utf-8")
    import site_blocks as _sb  # noqa: PLC0415  (la CSS du site : un seul endroit)
    pavillons_cours.ecrire_pages(dossier, f"{_sb.CSS}{CSS}{pavillons_cours.CSS}")
    return "cours.html"


def main() -> int:
    if "--ecrire" not in sys.argv:
        print(__doc__)
        return 0
    ecrire_page(SITE)
    print(f"{SITE / 'cours.html'} · {len(CHAPITRES)} chapitres · {len(LANGUES)} langues")
    return 0


if __name__ == "__main__":
    sys.exit(main())
