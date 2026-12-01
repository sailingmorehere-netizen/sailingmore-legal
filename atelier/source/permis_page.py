#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Page de référence des permis de plaisance : `permis-bateau-europe[-<l>].html`, une page par langue.

Tâche 28 (01/12/2026). Seule source : ce fichier. Périmètre arrêté par Nicolas le 30/11 : les neuf pays dont
les six langues prêtes couvrent la langue (39 titres). Tâche 29 : les certificats volontaires ont une fiche chacun
(données dans permis_volontaires.py).
Les autres pays ne sont pas cités (9-cours/PERMIS-MIS-EN-PROJET.md).
Règle : chaque seuil vient d'une source lue le 01/12/2026, citée sous le pays. Une prérogative non relue est
écrite « voir l'autorité », jamais devinée. Aucun chiffre de volume.

    python3 scripts/permis_page.py
"""
from __future__ import annotations

import html as H
import json
import os
import sys
from pathlib import Path

ICI = Path(os.environ.get("SAILINGMORE_RACINE") or Path(__file__).resolve().parents[1])
sys.path.insert(0, str(Path(__file__).resolve().parent))

import permis_volontaires as PV  # noqa: E402

SITE = ICI / "projets/sailingmore/site"
BASE = "https://sailingmore.fr/"
LANGS = ("fr", "en", "de", "it", "es", "pt")
LOCALE = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "it": "it_IT", "es": "es_ES", "pt": "pt_PT"}
RELEVE = "2026-12-01"


def fichier(l: str) -> str:
    return "permis-bateau-europe.html" if l == "fr" else f"permis-bateau-europe-{l}.html"


def T(fr, en, de, it, es, pt) -> dict:
    return dict(zip(LANGS, (fr, en, de, it, es, pt)))


UI = {
 "titre": T("Permis bateau en Europe : qui exige quoi, dans 9 pays",
            "Boating licences in Europe: who requires what, 9 countries",
            "Bootsführerschein in Europa: wer verlangt was, 9 Länder",
            "Patente nautica in Europa: chi richiede cosa, 9 Paesi",
            "Titulaciones náuticas en Europa: quién exige qué, 9 países",
            "Carta náutica na Europa: quem exige o quê, em 9 países"),
 "desc": T("France, Italie, Allemagne, Espagne, Portugal, Belgique, Suisse, Royaume-Uni, Irlande : titre exigé, à partir de quel bateau, ce qu'il permet. Sources.",
           "France, Italy, Germany, Spain, Portugal, Belgium, Switzerland, UK, Ireland: which licence is required, for which boat, what it allows. With sources.",
           "Frankreich, Italien, Deutschland, Spanien, Portugal, Belgien, Schweiz, Großbritannien, Irland: welcher Schein, für welches Boot, was er erlaubt.",
           "Francia, Italia, Germania, Spagna, Portogallo, Belgio, Svizzera, Regno Unito, Irlanda: quale titolo serve, per quale barca, cosa permette. Con fonti.",
           "Francia, Italia, Alemania, España, Portugal, Bélgica, Suiza, Reino Unido e Irlanda: qué título se exige, para qué barco y qué permite. Con fuentes.",
           "França, Itália, Alemanha, Espanha, Portugal, Bélgica, Suíça, Reino Unido e Irlanda: que carta é exigida, para que barco e o que permite. Com fontes."),
 "chapo": T("Pour chaque pays : le permis est-il obligatoire pour un voilier de plaisance, à partir de quel bateau, et ce que permet chaque titre. Les sources sont citées pays par pays.",
            "For each country: is a licence compulsory for a pleasure sailing boat, from what kind of boat, and what each qualification allows. Sources are given country by country.",
            "Für jedes Land: Ist für eine Segelyacht in der Freizeit ein Schein Pflicht, ab welchem Boot, und was erlaubt jeder Nachweis. Die Quellen stehen bei jedem Land.",
            "Per ogni Paese: il titolo è obbligatorio per una barca a vela da diporto, da quale barca, e cosa permette ogni titolo. Le fonti sono indicate Paese per Paese.",
            "Para cada país: si el título es obligatorio para un velero de recreo, a partir de qué barco y qué permite cada uno. Las fuentes se citan país por país.",
            "Para cada país: se a carta é obrigatória num veleiro de recreio, a partir de que barco e o que permite cada título. As fontes são indicadas país a país."),
 "avert": T("Information indicative, relevée le 1er décembre 2026. Seul le texte officiel fait foi. La loi du pavillon du bateau et celle du pays où l'on navigue peuvent s'appliquer toutes les deux : vérifiez les deux.",
            "For guidance only, checked on 1 December 2026. Only the official text is authoritative. Both the law of the boat's flag and that of the country you sail in may apply: check both.",
            "Unverbindliche Angaben, Stand 1. Dezember 2026. Maßgeblich ist allein der amtliche Text. Das Recht des Flaggenstaats und das des befahrenen Landes können beide gelten: prüfen Sie beide.",
            "Informazioni indicative, rilevate il 1° dicembre 2026. Fa fede solo il testo ufficiale. Possono applicarsi sia la legge della bandiera sia quella del Paese in cui si naviga: verificare entrambe.",
            "Información orientativa, consultada el 1 de diciembre de 2026. Solo el texto oficial es válido. Pueden aplicarse la ley del pabellón y la del país donde se navega: compruebe ambas.",
            "Informação indicativa, consultada a 1 de dezembro de 2026. Só o texto oficial faz fé. Podem aplicar-se a lei da bandeira e a do país onde se navega: verifique ambas."),
 "resume": T("En un coup d'œil : le voilier de plaisance", "At a glance: pleasure sailing boats", "Auf einen Blick: Segelboote in der Freizeit",
             "In breve: la barca a vela da diporto", "De un vistazo: el velero de recreo", "Em resumo: o veleiro de recreio"),
 "pays": T("Pays", "Country", "Land", "Paese", "País", "País"),
 "regle": T("Pour un voilier", "For a sailing boat", "Für ein Segelboot", "Per una barca a vela", "Para un velero", "Para um veleiro"),
 "nb": T("Titres listés", "Titles listed", "Aufgeführte Nachweise", "Titoli elencati", "Títulos listados", "Títulos listados"),
 "titre_col": T("Titre", "Qualification", "Nachweis", "Titolo", "Título", "Título"),
 "permet": T("Ce qu'il permet", "What it allows", "Was er erlaubt", "Cosa permette", "Qué permite", "O que permite"),
 "sources": T("Sources", "Sources", "Quellen", "Fonti", "Fuentes", "Fontes"),
 "contenu": T("Partie écrite", "Written part", "Schriftlicher Teil", "Parte scritta", "Parte escrita", "Parte escrita"),
 "radio": T("Les certificats radio", "Radio certificates", "Funkzeugnisse", "I certificati radio", "Los certificados de radio", "Os certificados de rádio"),
 "radio_chapo": T("La radio relève d'un certificat distinct ou, dans certains pays, du titre de conduite. Les conditions changent selon le pays, l'équipement et la zone : vérifiez auprès de l'autorité. En France, le permis plaisance permet d'utiliser la VHF dans les eaux territoriales françaises. Au Portugal, les cartes de patrão local, de costa et de alto-mar habilitent à utiliser les équipements du SMDSM.",
                  "Radio is covered by a separate certificate or, in some countries, by the boating licence. Conditions vary with country, equipment and area: check with the authority. In France, the pleasure boat licence allows VHF use in French territorial waters. In Portugal, the patrão local, de costa and de alto-mar licences allow their holders to operate GMDSS equipment.",
                  "Funk ist über ein eigenes Zeugnis oder in manchen Ländern über den Führerschein geregelt. Die Bedingungen hängen von Land, Gerät und Gebiet ab: bei der Behörde prüfen. In Frankreich erlaubt der Sportbootschein die UKW-Nutzung in französischen Hoheitsgewässern. In Portugal berechtigen die Scheine patrão local, de costa und de alto-mar zur Bedienung von GMDSS-Geräten.",
                  "La radio richiede un certificato distinto oppure, in alcuni Paesi, è coperta dal titolo di condotta. Le condizioni cambiano secondo Paese, apparato e zona: verificare presso l'autorità. In Francia la patente da diporto consente l'uso del VHF nelle acque territoriali francesi. In Portogallo le carte di patrão local, de costa e de alto-mar abilitano agli apparati GMDSS.",
                  "La radio requiere un certificado aparte o, en algunos países, la cubre el título náutico. Las condiciones cambian según el país, el equipo y la zona: consulte a la autoridad. En Francia, el permiso de recreo permite usar la VHF en aguas territoriales francesas. En Portugal, las cartas de patrão local, de costa y de alto-mar habilitan para los equipos del SMSSM.",
                  "A rádio exige um certificado próprio ou, em alguns países, é abrangida pela carta. As condições variam com o país, o equipamento e a zona: confirme junto da autoridade. Em França, a carta de recreio permite usar o VHF nas águas territoriais francesas. Em Portugal, as cartas de patrão local, de costa e de alto-mar habilitam a operar equipamentos GMDSS."),
 "cours": T("Voir les cours théoriques", "See the theory courses", "Zu den Theoriekursen", "Vai ai corsi di teoria", "Ver los cursos de teoría", "Ver os cursos teóricos"),
 "non_relue": T("lien officiel que nous n'avons pas pu ouvrir", "official link we could not open", "amtlicher Link, den wir nicht öffnen konnten",
                "link ufficiale che non abbiamo potuto aprire", "enlace oficial que no pudimos abrir", "ligação oficial que não conseguimos abrir"),
 "langues": T("Langue de cette page", "Language of this page", "Sprache dieser Seite", "Lingua di questa pagina", "Idioma de esta página", "Idioma desta página"),
 "consulte": T("consultées le 01/12/2026", "checked on 01/12/2026", "abgerufen am 01.12.2026", "consultate il 01/12/2026", "consultadas el 01/12/2026", "consultadas a 01/12/2026"),
}

# Statuts du voilier de plaisance
NON = T("Pas exigé", "Not required", "Nicht vorgeschrieben", "Non richiesto", "No se exige", "Não exigida")
OUI = T("Obligatoire", "Compulsory", "Pflicht", "Obbligatorio", "Obligatorio", "Obrigatória")
SEUIL = T("Obligatoire au-delà d'un seuil", "Compulsory above a threshold", "Ab einem Schwellenwert Pflicht",
          "Obbligatorio oltre una soglia", "Obligatorio a partir de un límite", "Obrigatória acima de um limite")

VOIR = T("Prérogatives et limites : voir l'autorité.", "Scope and limits: see the authority.", "Umfang und Grenzen: siehe Behörde.",
         "Abilitazione e limiti: vedere l'autorità.", "Atribuciones y límites: consulte a la autoridad.", "Prerrogativas e limites: ver a autoridade.")
FACULTATIF = T("Certificat volontaire pour la plaisance privée. Reconnaissance à l'étranger décidée par le pays visité et par l'État du pavillon.",
               "Voluntary for private pleasure boating. Acceptance abroad is decided by the visited country and the flag state.",
               "Für die private Freizeitschifffahrt freiwillig. Über die Anerkennung im Ausland entscheiden das besuchte Land und der Flaggenstaat.",
               "Volontario per il diporto privato. Il riconoscimento all'estero è deciso dal Paese visitato e dallo Stato di bandiera.",
               "Voluntario en la náutica de recreo privada. El reconocimiento en el extranjero lo deciden el país visitado y el Estado del pabellón.",
               "Voluntário no recreio privado. O reconhecimento no estrangeiro é decidido pelo país visitado e pelo Estado de bandeira.")

_RYA_ABROAD = ("RYA — Evidence of competence abroad", "https://www.rya.org.uk/our-services/icc/evidence-of-competence/")

PAYS = [
 {"id": "fr", "nom": T("France", "France", "Frankreich", "Francia", "Francia", "França"), "statut": NON,
  "court": T("en mer", "at sea", "auf See", "in mare", "en el mar", "no mar"),
  "regle": T("En mer, aucun permis n'est exigé pour un voilier. Le permis est obligatoire pour un bateau de plaisance à moteur de plus de 4,5 kW (6 ch).",
             "At sea, no licence is required for a sailing vessel. A licence is compulsory for a motor pleasure boat above 4.5 kW (6 hp).",
             "Auf See ist für Segelfahrzeuge kein Führerschein nötig. Für Motorsportboote über 4,5 kW (6 PS) ist er Pflicht.",
             "In mare non serve alcuna patente per le unità a vela. È obbligatoria per le unità a motore da diporto oltre 4,5 kW (6 CV).",
             "En el mar no se exige permiso para un velero. Es obligatorio para un barco de recreo a motor de más de 4,5 kW (6 CV).",
             "No mar não é exigida carta para um veleiro. É obrigatória num barco de recreio a motor com mais de 4,5 kW (6 cv)."),
  "titres": [
   ("Permis plaisance, option côtière", T("Bateau à moteur en mer, jusqu'à 6 milles d'un abri.", "Motor boat at sea, up to 6 nm from a safe haven.", "Motorboot auf See, bis 6 sm von einem Schutzplatz.", "Barca a motore in mare, fino a 6 miglia da un riparo.", "Barco a motor en el mar, hasta 6 millas de un abrigo.", "Barco a motor no mar, até 6 milhas de um abrigo.")),
   ("Extension hauturière", T("En mer, sans limite de distance.", "At sea, no distance limit.", "Auf See ohne Entfernungsgrenze.", "In mare, senza limiti di distanza.", "En el mar, sin límite de distancia.", "No mar, sem limite de distância.")),
   ("Permis plaisance, option eaux intérieures", T("Rivières, canaux et eaux intérieures, au moteur.", "Rivers, canals and inland waters, under power.", "Flüsse, Kanäle und Binnengewässer, mit Motor.", "Fiumi, canali e acque interne, a motore.", "Ríos, canales y aguas interiores, a motor.", "Rios, canais e águas interiores, a motor.")),
   ("Extension grande plaisance eaux intérieures", T("Grandes unités en eaux intérieures (à partir de 20 m).", "Large boats on inland waters (20 m and over).", "Große Fahrzeuge auf Binnengewässern (ab 20 m).", "Grandi unità in acque interne (da 20 m).", "Grandes embarcaciones en aguas interiores (desde 20 m).", "Grandes embarcações em águas interiores (a partir de 20 m)."))],
  "sources": [("Ministère chargé de la mer — Le permis plaisance (mise à jour du 17/04/2026)", "https://www.mer.gouv.fr/le-permis-plaisance-permis-de-conduire-les-bateaux-de-plaisance-moteur")]},

 {"id": "it", "nom": T("Italie", "Italy", "Italien", "Italia", "Italia", "Itália"), "statut": SEUIL,
  "court": T("au-delà de 6 milles ou selon le moteur", "beyond 6 nm or depending on engine", "über 6 sm oder je nach Motor", "oltre 6 miglia o secondo il motore", "más allá de 6 millas o según el motor", "além de 6 milhas ou conforme o motor"),
  "regle": T("Jusqu'à 24 m, la patente est obligatoire au-delà de 6 milles de la côte, sur tout jet-ski, ou, plus près, avec un moteur dépassant 30 kW (40,8 ch) ou les seuils de cylindrée du code. La règle vaut aussi pour un voilier à moteur auxiliaire. Au-delà de 24 m : patente pour navire de plaisance.",
             "Up to 24 m, a licence is compulsory beyond 6 nm from the coast, on any personal watercraft, or closer in with an engine above 30 kW (40.8 hp) or the code's displacement thresholds. This also applies to a sailing boat with an auxiliary engine. Over 24 m: the licence for pleasure ships.",
             "Bis 24 m ist die Patente Pflicht jenseits von 6 sm vor der Küste, auf jedem Wassermotorrad oder näher unter Land bei einem Motor über 30 kW (40,8 PS) bzw. über den Hubraumgrenzen des Gesetzbuchs. Das gilt auch für Segelboote mit Hilfsmotor. Über 24 m: Patent für Sportschiffe.",
             "Fino a 24 m la patente è obbligatoria oltre le 6 miglia dalla costa, su qualsiasi moto d'acqua, o più vicino con un motore oltre 30 kW (40,8 CV) o oltre le cilindrate del codice. Vale anche per una barca a vela con motore ausiliario. Oltre 24 m: patente per navi da diporto.",
             "Hasta 24 m, la patente es obligatoria más allá de 6 millas de la costa, en cualquier moto náutica o, más cerca, con un motor de más de 30 kW (40,8 CV) o que supere las cilindradas del código. También para un velero con motor auxiliar. Más de 24 m: patente para buques de recreo.",
             "Até 24 m, a carta é obrigatória além de 6 milhas da costa, em qualquer mota de água ou, mais perto, com motor acima de 30 kW (40,8 cv) ou das cilindradas do código. Aplica-se também a um veleiro com motor auxiliar. Acima de 24 m: carta para navios de recreio."),
  "titres": [
   ("Patente A, entro 12 miglia", T("Natanti et embarcations de plaisance (moteur, voile, mixte) jusqu'à 12 milles de la côte.", "Pleasure craft (power, sail, both) up to 12 nm from the coast.", "Sportboote (Motor, Segel, beides) bis 12 sm vor der Küste.", "Natanti e imbarcazioni da diporto (motore, vela, misti) entro 12 miglia dalla costa.", "Embarcaciones de recreo (motor, vela, mixtas) hasta 12 millas de la costa.", "Embarcações de recreio (motor, vela, mistas) até 12 milhas da costa.")),
   ("Patente A, senza alcun limite", T("Les mêmes unités, sans limite de distance.", "The same craft, no distance limit.", "Dieselben Boote ohne Entfernungsgrenze.", "Le stesse unità, senza limiti dalla costa.", "Las mismas embarcaciones, sin límite de distancia.", "As mesmas embarcações, sem limite de distância.")),
   ("Patente B", T("Commandement des navires de plaisance (plus de 24 m).", "Command of pleasure ships (over 24 m).", "Führen von Sportschiffen (über 24 m).", "Comando di navi da diporto (oltre 24 m).", "Mando de buques de recreo (más de 24 m).", "Comando de navios de recreio (mais de 24 m).")),
   ("Patente C", T("Direction nautique d'unités jusqu'à 24 m, pour des titulaires soumis à des conditions médicales, avec à bord une personne majeure apte aux manœuvres.", "Nautical direction of craft up to 24 m, for holders under medical conditions, with a capable adult on board.", "Nautische Leitung von Booten bis 24 m für Inhaber mit medizinischen Auflagen, mit einer geeigneten volljährigen Person an Bord.", "Direzione nautica di unità fino a 24 m, per titolari con condizioni mediche, con a bordo un maggiorenne idoneo.", "Dirección náutica de embarcaciones de hasta 24 m para titulares con condiciones médicas, con un adulto capaz a bordo.", "Direção náutica de embarcações até 24 m para titulares com condições médicas, com um adulto apto a bordo.")),
   ("Patente D1", T("Dès 16 ans. De jour seulement : unités jusqu'à 12 m, eaux intérieures et mer jusqu'à 6 milles ; jet-ski jusqu'à 1 mille. Moteur de 85 kW (115,6 ch) au plus, avec limites de cylindrée. Avant 18 ans : natanti et jet-skis seulement.", "From age 16. Daylight only: craft up to 12 m, inland waters and sea up to 6 nm; personal watercraft up to 1 nm. Engine no more than 85 kW (115.6 hp), with displacement limits. Under 18: natanti (small craft) and personal watercraft only.", "Ab 16 Jahren. Nur bei Tag: Boote bis 12 m, Binnengewässer und See bis 6 sm; Wassermotorrad bis 1 sm. Motor höchstens 85 kW (115,6 PS), mit Hubraumgrenzen. Unter 18: nur Natanti (Kleinboote) und Wassermotorräder.", "Dai 16 anni. Solo diurna: unità fino a 12 m, acque interne e marittime entro 6 miglia; moto d'acqua entro 1 miglio. Motore non oltre 85 kW (115,6 CV), con limiti di cilindrata. Fino a 18 anni: solo natanti e moto d'acqua.", "Desde los 16 años. Solo de día: embarcaciones de hasta 12 m, aguas interiores y mar hasta 6 millas; moto náutica hasta 1 milla. Motor de 85 kW (115,6 CV) como máximo, con límites de cilindrada. Menores de 18: solo natanti (pequeñas) y motos náuticas.", "A partir dos 16 anos. Só de dia: embarcações até 12 m, águas interiores e mar até 6 milhas; mota de água até 1 milha. Motor até 85 kW (115,6 cv), com limites de cilindrada. Menores de 18: só natanti (pequenas) e motas de água.")),
   ("Patente D2", T("Titre spécial pour natanti et embarcations (sans jet-ski), pour les personnes qui n'ont pas les conditions médicales des titres A, B ou D1 ; limites fixées par l'avis médical.", "Special licence for pleasure craft (not personal watercraft) for people who do not meet the medical requirements for A, B or D1; limits set by the medical assessment.", "Sonderschein für Sportboote (ohne Wassermotorrad) für Personen, die die medizinischen Anforderungen für A, B oder D1 nicht erfüllen; Auflagen nach ärztlichem Befund.", "Abilitazione speciale per natanti e imbarcazioni (non moto d'acqua) per chi non ha i requisiti sanitari per A, B o D1; limiti secondo l'accertamento medico.", "Título especial para embarcaciones (sin moto náutica) para quienes no reúnen los requisitos médicos de A, B o D1; límites según el informe médico.", "Carta especial para embarcações (sem motas de água) para quem não reúne os requisitos médicos de A, B ou D1; limites conforme a avaliação médica."))],
  "sources": [("D.lgs. 171/2005, art. 39 — texte reproduit par Brocardi (à jour au 08/08/2026)", "https://www.brocardi.it/codice-della-nautica-da-diporto/titolo-ii/capo-iv/art39.html"),
              ("Gazzetta Ufficiale, 21/09/2024 — D.M. 133/2024, art. 27-bis (D1, D2)", "https://www.gazzettaufficiale.it/eli/gu/2024/09/21/222/so/35/sg/pdf"),
              ("MIT — D.I. 146/2008, art. 25-27 (A, B, C)", "https://www.mit.gov.it/node/1829")]},

 {"id": "de", "nom": T("Allemagne", "Germany", "Deutschland", "Germania", "Alemania", "Alemanha"), "statut": SEUIL,
  "court": T("selon le moteur et le plan d'eau", "depending on engine and waters", "je nach Motor und Gewässer", "secondo motore e acque", "según el motor y las aguas", "conforme o motor e as águas"),
  "regle": T("Sur les voies fédérales, aucun permis si le moteur ne dépasse pas 11,03 kW (thermique) ou 7,5 kW (électrique). Au-dessus : SBF See en mer, SBF Binnen à l'intérieur (bateaux de moins de 20 m). Sous voile, à l'intérieur, un permis n'est exigé que sur les voies berlinoises listées en annexe 8. Un voilier dont le moteur dépasse le seuil relève de la règle moteur. D'autres plans d'eau ont leurs propres règles.",
             "On federal waterways, no licence if the engine does not exceed 11.03 kW (combustion) or 7.5 kW (electric). Above that: SBF See at sea, SBF Binnen inland (boats under 20 m). Under sail inland, a licence is needed only on the Berlin waterways listed in annex 8. A sailing boat with an engine above the threshold falls under the engine rule. Other waters have their own rules.",
             "Auf Bundeswasserstraßen ist kein Schein nötig, wenn der Motor höchstens 11,03 kW (Verbrenner) oder 7,5 kW (Elektro) leistet. Darüber: SBF See auf Seeschifffahrtsstraßen, SBF Binnen auf Binnenschifffahrtsstraßen (Boote unter 20 m). Unter Segel ist binnen nur auf den Berliner Wasserstraßen der Anlage 8 ein Schein nötig. Für Segelboote mit stärkerem Motor gilt die Motorregel. Andere Gewässer haben eigene Regeln.",
             "Sulle vie navigabili federali non serve alcun titolo se il motore non supera 11,03 kW (termico) o 7,5 kW (elettrico). Oltre: SBF See in mare, SBF Binnen nelle acque interne (barche sotto i 20 m). A vela, nelle acque interne, il titolo serve solo sulle vie di Berlino elencate nell'allegato 8. Una barca a vela con motore oltre soglia segue la regola del motore. Altre acque hanno regole proprie.",
             "En las vías federales no se exige título si el motor no supera 11,03 kW (combustión) o 7,5 kW (eléctrico). Por encima: SBF See en el mar y SBF Binnen en aguas interiores (barcos de menos de 20 m). A vela en el interior, solo se exige en las vías de Berlín del anexo 8. Un velero con motor por encima del límite sigue la regla del motor. Otras aguas tienen sus propias normas.",
             "Nas vias federais não é exigida carta se o motor não ultrapassar 11,03 kW (combustão) ou 7,5 kW (elétrico). Acima disso: SBF See no mar e SBF Binnen em águas interiores (barcos com menos de 20 m). À vela no interior, só é exigida nas vias de Berlim do anexo 8. Um veleiro com motor acima do limite segue a regra do motor. Outras águas têm regras próprias."),
  "titres": [
   ("Sportbootführerschein See (SBF See)", T("Obligatoire au-delà du seuil moteur sur les voies maritimes, sans limite de longueur.", "Required above the engine threshold on maritime waterways, any length.", "Pflicht oberhalb der Motorgrenze auf Seeschifffahrtsstraßen, ohne Längenbegrenzung.", "Obbligatorio oltre la soglia motore sulle vie marittime, senza limite di lunghezza.", "Obligatorio por encima del límite de motor en vías marítimas, sin límite de eslora.", "Obrigatória acima do limite do motor nas vias marítimas, sem limite de comprimento.")),
   ("Sportbootführerschein Binnen (SBF Binnen)", T("Voies intérieures, bateaux de moins de 20 m, au moteur ou sous voile selon la règle ci-dessus.", "Inland waterways, boats under 20 m, for power or sail under the rule above.", "Binnenschifffahrtsstraßen, Boote unter 20 m, Motor oder Segel nach obiger Regel.", "Vie interne, barche sotto i 20 m, a motore o a vela secondo la regola sopra.", "Vías interiores, barcos de menos de 20 m, a motor o vela según la regla anterior.", "Vias interiores, barcos com menos de 20 m, a motor ou à vela conforme a regra acima.")),
   ("Sportküstenschifferschein (SKS)", T("Qualification volontaire en plaisance privée, navigation côtière.", "Voluntary for private boating; coastal sailing.", "Für private Fahrten freiwillig; Küstenfahrt.", "Facoltativo nel diporto privato; navigazione costiera.", "Voluntario en recreo privado; navegación costera.", "Voluntário no recreio privado; navegação costeira.")),
   ("Sportseeschifferschein (SSS)", VOIR),
   ("Sporthochseeschifferschein (SHS)", VOIR),
   ("Kapitän NK 100", T("Attention : ce n'est pas un permis de plaisance. C'est un brevet professionnel (STCW) : navires de moins de 100 GT et 300 kW, navigation nationale à 6 milles au plus de la côte allemande, 12 passagers au plus.", "Note: this is not a pleasure licence. It is a professional (STCW) certificate: ships under 100 GT and 300 kW, national voyages within 6 nm of the German coast, at most 12 passengers.", "Achtung: kein Sportbootschein, sondern ein Berufszeugnis (STCW): Schiffe unter 100 BRZ und bis 300 kW, nationale Fahrt bis 6 sm vor der deutschen Küste, höchstens 12 Fahrgäste.", "Attenzione: non è un titolo da diporto ma un certificato professionale (STCW): navi sotto 100 GT e 300 kW, navigazione nazionale entro 6 miglia dalla costa tedesca, al massimo 12 passeggeri.", "Atención: no es un título de recreo, sino un certificado profesional (STCW): buques de menos de 100 GT y hasta 300 kW, navegación nacional a un máximo de 6 millas de la costa alemana y 12 pasajeros.", "Atenção: não é uma carta de recreio, mas um certificado profissional (STCW): navios com menos de 100 GT e até 300 kW, navegação nacional até 6 milhas da costa alemã, no máximo 12 passageiros."))],
  "sources": [("Sportbootführerscheinverordnung (SpFV), §§ 1, 3-6", "https://www.gesetze-im-internet.de/spfv/BJNR101610017.html"),
              ("Seeleute-Befähigungsverordnung (See-BV), § 29", "https://www.gesetze-im-internet.de/see-bv/__29.html")]},

 {"id": "es", "nom": T("Espagne", "Spain", "Spanien", "Spagna", "España", "Espanha"), "statut": SEUIL,
  "court": T("au-delà de 6 m", "over 6 m", "über 6 m", "oltre 6 m", "más de 6 m", "mais de 6 m"),
  "regle": T("Sans titre : voilier jusqu'à 6 m en usage sportif, ou bateau à moteur privé jusqu'à 5 m et 15 ch, de jour, à 2 milles au plus du port ou de la plage de départ, à partir de 18 ans (jet-skis exclus ; version en vigueur depuis le 01/10/2026). Au-delà, un titre est nécessaire.",
             "No qualification needed for sailing boats up to 6 m used for sport, or private motor boats up to 5 m and 15 hp, by day, within 2 nm of the departure harbour or beach, from age 18 (personal watercraft excluded; version in force since 01/10/2026). Beyond that, a qualification is required.",
             "Ohne Schein: Segelboote bis 6 m zu Sportzwecken oder private Motorboote bis 5 m und 15 PS, bei Tag, höchstens 2 sm vom Ausgangshafen oder Strand, ab 18 Jahren (ohne Wassermotorräder; Fassung seit 01.10.2026). Darüber hinaus ist ein Schein nötig.",
             "Senza titolo: barche a vela fino a 6 m per uso sportivo, o barche a motore private fino a 5 m e 15 CV, di giorno, entro 2 miglia dal porto o dalla spiaggia di partenza, dai 18 anni (escluse le moto d'acqua; testo in vigore dal 01/10/2026). Oltre serve un titolo.",
             "Sin titulación: vela hasta 6 m de eslora en uso deportivo, o motor de uso privado hasta 5 m y 15 CV, de día, a no más de 2 millas del puerto o playa de salida, con 18 años cumplidos (motos náuticas excluidas; redacción en vigor desde el 01/10/2026). Por encima se necesita título.",
             "Sem título: veleiros até 6 m em uso desportivo, ou barcos a motor privados até 5 m e 15 cv, de dia, até 2 milhas do porto ou praia de partida, a partir dos 18 anos (excluídas motas de água; versão em vigor desde 01/10/2026). Acima disso é necessário título."),
  "titres": [
   ("Licencia de Navegación", T("Embarcations jusqu'à 6 m et jet-skis, de jour, à 2 milles au plus d'un abri. Délivrée par les fédérations et écoles après une formation.", "Boats up to 6 m and personal watercraft, by day, within 2 nm of shelter. Issued by federations and schools after training.", "Boote bis 6 m und Wassermotorräder, bei Tag, höchstens 2 sm von einem Schutzplatz. Ausgestellt von Verbänden und Schulen nach Schulung.", "Imbarcazioni fino a 6 m e moto d'acqua, di giorno, entro 2 miglia da un riparo. Rilasciata da federazioni e scuole dopo un corso.", "Embarcaciones de hasta 6 m y motos náuticas, de día, a no más de 2 millas de un abrigo. La expiden federaciones y escuelas tras la formación.", "Embarcações até 6 m e motas de água, de dia, até 2 milhas de um abrigo. Emitida por federações e escolas após formação.")),
   ("Patrón para Navegación Básica (PNB)", T("Moteur jusqu'à 8 m, à 5 milles au plus d'un abri ; voile jusqu'à 8 m avec le complément voile.", "Power up to 8 m, within 5 nm of shelter; sail up to 8 m with the sailing add-on.", "Motor bis 8 m, höchstens 5 sm von einem Schutzplatz; Segel bis 8 m mit Segelzusatz.", "Motore fino a 8 m, entro 5 miglia da un riparo; vela fino a 8 m con l'abilitazione complementare.", "Motor hasta 8 m, a no más de 5 millas de un abrigo; vela hasta 8 m con la atribución complementaria.", "Motor até 8 m, até 5 milhas de um abrigo; vela até 8 m com o complemento de vela.")),
   ("Patrón de Embarcaciones de Recreo (PER)", T("Moteur jusqu'à 15 m, à 12 milles de la côte, et entre îles des Baléares ou des Canaries ; voile et extensions par attributions complémentaires.", "Power up to 15 m, 12 nm from the coast, and between Balearic or Canary islands; sail and extensions through add-ons.", "Motor bis 15 m, bis 12 sm vor der Küste sowie zwischen den Balearen bzw. Kanaren; Segel und Erweiterungen als Zusatz.", "Motore fino a 15 m, entro 12 miglia dalla costa e tra le isole delle Baleari o Canarie; vela ed estensioni come abilitazioni complementari.", "Motor hasta 15 m, a 12 millas de la costa y entre islas de Baleares o Canarias; vela y ampliaciones como atribuciones complementarias.", "Motor até 15 m, a 12 milhas da costa e entre ilhas das Baleares ou Canárias; vela e extensões como complementos.")),
   ("Patrón de Yate", T("Moteur jusqu'à 24 m, à 150 milles de la côte ; voile avec le complément.", "Power up to 24 m, 150 nm from the coast; sail with the add-on.", "Motor bis 24 m, bis 150 sm vor der Küste; Segel mit Zusatz.", "Motore fino a 24 m, entro 150 miglia dalla costa; vela con il complemento.", "Motor hasta 24 m, a 150 millas de la costa; vela con la atribución complementaria.", "Motor até 24 m, a 150 milhas da costa; vela com o complemento.")),
   ("Capitán de Yate", T("Moteur jusqu'à 24 m, sans limite géographique ; voile avec le complément.", "Power up to 24 m, no geographical limit; sail with the add-on.", "Motor bis 24 m ohne geografische Grenze; Segel mit Zusatz.", "Motore fino a 24 m, senza limiti geografici; vela con il complemento.", "Motor hasta 24 m, sin límites geográficos; vela con la atribución complementaria.", "Motor até 24 m, sem limites geográficos; vela com o complemento."))],
  "sources": [("BOE — Real Decreto 875/2014, art. 7-11 (texte consolidé, modifié par le RD 1188/2025)", "https://www.boe.es/buscar/act.php?id=BOE-A-2014-10344")]},

 {"id": "pt", "nom": T("Portugal", "Portugal", "Portugal", "Portogallo", "Portugal", "Portugal"), "statut": OUI,
  "court": T("toute embarcation de plaisance", "any recreational craft", "jedes Sportboot", "ogni unità da diporto", "toda embarcación de recreo", "qualquer embarcação de recreio"),
  "regle": T("Une embarcation de plaisance ne peut naviguer que sous le commandement d'un titulaire de la carta de navegador de recreio adaptée (ou d'un marin professionnel habilité). Les cartes des autres États de l'UE sont reconnues.",
             "A recreational craft may only sail under the command of someone holding the appropriate carta de navegador de recreio (or a qualified professional seafarer). Licences from other EU states are recognised.",
             "Ein Sportboot darf nur unter Führung einer Person mit passender carta de navegador de recreio (oder eines befähigten Berufsseemanns) fahren. Scheine anderer EU-Staaten werden anerkannt.",
             "Un'unità da diporto può navigare solo al comando di chi ha la carta de navegador de recreio adeguata (o di un marittimo abilitato). I titoli degli altri Stati UE sono riconosciuti.",
             "Una embarcación de recreo solo puede navegar al mando de quien tenga la carta de navegador de recreio adecuada (o de un marino profesional habilitado). Se reconocen los títulos de otros Estados de la UE.",
             "As embarcações de recreio só podem navegar sob o comando de quem tenha a carta de navegador de recreio adequada (ou de marítimos habilitados). As cartas de outros Estados-membros da UE são reconhecidas."),
  "titres": [
   ("Marinheiro Júnior", T("Dès 8 ans : jusqu'à 6 m et 4,5 kW, de jour, à 1 mille de la ligne de basse mer et 3 milles d'un port abri.", "From age 8: up to 6 m and 4.5 kW, by day, within 1 nm of the low-water line and 3 nm of a harbour of refuge.", "Ab 8 Jahren: bis 6 m und 4,5 kW, bei Tag, bis 1 sm von der Niedrigwasserlinie und 3 sm von einem Schutzhafen.", "Dagli 8 anni: fino a 6 m e 4,5 kW, di giorno, entro 1 miglio dalla linea di bassa marea e 3 da un porto rifugio.", "Desde los 8 años: hasta 6 m y 4,5 kW, de día, a 1 milla de la línea de bajamar y 3 de un puerto de abrigo.", "A partir dos 8 anos: até 6 m e 4,5 kW, de dia, até 1 milha da linha de baixa-mar e 3 de um porto de abrigo.")),
   ("Marinheiro", T("De jour, à 3 milles de la côte et 10 d'un port abri. De 16 à 18 ans : jusqu'à 6 m et 22,5 kW (jet-skis inclus) ; après 18 ans : jusqu'à 12 m.", "By day, 3 nm from the coast and 10 from a harbour of refuge. Age 16-18: up to 6 m and 22.5 kW (personal watercraft included); over 18: up to 12 m.", "Bei Tag, 3 sm vor der Küste und 10 sm vom Schutzhafen. 16-18 Jahre: bis 6 m und 22,5 kW (inkl. Wassermotorräder); über 18: bis 12 m.", "Di giorno, entro 3 miglia dalla costa e 10 da un porto rifugio. 16-18 anni: fino a 6 m e 22,5 kW (moto d'acqua incluse); oltre 18: fino a 12 m.", "De día, a 3 millas de la costa y 10 de un puerto de abrigo. De 16 a 18 años: hasta 6 m y 22,5 kW (motos incluidas); mayores de 18: hasta 12 m.", "De dia, até 3 milhas da costa e 10 de um porto de abrigo. Dos 16 aos 18 anos: até 6 m e 22,5 kW (incluindo motas de água); maiores de 18: até 12 m.")),
   ("Patrão Local", T("En vue de la côte : 6 milles de la côte au plus et 25 milles d'un port abri.", "In sight of land: up to 6 nm from the coast and 25 nm from a harbour of refuge.", "In Küstensicht: höchstens 6 sm vor der Küste und 25 sm vom Schutzhafen.", "In vista della costa: entro 6 miglia dalla costa e 25 da un porto rifugio.", "A la vista de la costa: hasta 6 millas de la costa y 25 de un puerto de abrigo.", "À vista da costa: até 6 milhas da costa e 25 de um porto de abrigo.")),
   ("Patrão de Costa", T("Jusqu'à 40 milles de la côte.", "Up to 40 nm from the coast.", "Bis 40 sm vor der Küste.", "Fino a 40 miglia dalla costa.", "Hasta 40 millas de la costa.", "Até 40 milhas da costa.")),
   ("Patrão de Alto Mar", T("Sans limite de zone.", "No area limit.", "Ohne Fahrtgebietsgrenze.", "Senza limiti di zona.", "Sin límite de zona.", "Sem limite de área."))],
  "sources": [("Decreto-Lei n.º 93/2018, art. 35.º e 39.º (PGD Lisboa)", "https://www.pgdlisboa.pt/leis/lei_mostra_articulado.php?nid=2955&tabela=leis&so_miolo=S")]},

 {"id": "be", "nom": T("Belgique", "Belgium", "Belgien", "Belgio", "Bélgica", "Bélgica"), "statut": SEUIL,
  "court": T("plus de 15 m", "over 15 m", "über 15 m", "oltre 15 m", "más de 15 m", "mais de 15 m"),
  "regle": T("En usage privé, un brevet est exigé pour un bateau de plus de 15 m ou capable de dépasser 20 km/h. En dessous, un voilier n'en demande pas (le pavillon étranger peut imposer sa propre règle). L'usage commercial obéit à d'autres règles.",
             "For private use, a certificate is required for a boat over 15 m or able to exceed 20 km/h. Below that, a sailing boat needs none (a foreign flag may impose its own rule). Commercial use follows other rules.",
             "Privat ist ein Brevet nötig für Boote über 15 m oder solche, die schneller als 20 km/h fahren können. Darunter braucht ein Segelboot keines (eine fremde Flagge kann eigene Regeln haben). Gewerblich gelten andere Regeln.",
             "Per uso privato serve un brevetto per barche oltre 15 m o capaci di superare 20 km/h. Sotto, una barca a vela non ne richiede (la bandiera estera può imporre una propria regola). L'uso commerciale segue altre regole.",
             "En uso privado se exige título para un barco de más de 15 m o capaz de superar 20 km/h. Por debajo, un velero no lo necesita (un pabellón extranjero puede imponer su propia norma). El uso comercial tiene otras reglas.",
             "Em uso privado é exigido um título para barcos com mais de 15 m ou capazes de ultrapassar 20 km/h. Abaixo disso, um veleiro não precisa (uma bandeira estrangeira pode impor regra própria). O uso comercial segue outras regras."),
  "titres": [
   ("Brevet de conduite restreint / Beperkt stuurbrevet", T("Eaux intérieures belges, sauf l'Escaut maritime inférieur.", "Belgian inland waters, except the Lower Sea Scheldt.", "Belgische Binnengewässer ohne die untere Seeschelde.", "Acque interne belghe, esclusa la Schelda marittima inferiore.", "Aguas interiores belgas, salvo el Escalda marítimo inferior.", "Águas interiores belgas, exceto o Baixo Escalda marítimo.")),
   ("Brevet de conduite général / Algemeen stuurbrevet", T("Eaux intérieures, Escaut maritime inférieur compris ; aussi la mer territoriale et la ZEE belges en usage privé.", "Inland waters including the Lower Sea Scheldt; also Belgian territorial sea and EEZ for private use.", "Binnengewässer einschließlich unterer Seeschelde; privat auch belgisches Küstenmeer und AWZ.", "Acque interne, Schelda marittima inferiore compresa; per uso privato anche mare territoriale e ZEE belgi.", "Aguas interiores incluido el Escalda marítimo inferior; en uso privado, también mar territorial y ZEE belgas.", "Águas interiores incluindo o Baixo Escalda marítimo; em uso privado, também o mar territorial e a ZEE belgas.")),
   ("Yachtman", VOIR),
   ("Yachtnavigator", T("S'obtient après le brevet de Yachtman. Prérogatives : voir l'autorité.", "Requires the Yachtman certificate first. Scope: see the authority.", "Setzt das Yachtman-Brevet voraus. Umfang: siehe Behörde.", "Richiede prima il brevetto Yachtman. Abilitazione: vedere l'autorità.", "Requiere antes el título Yachtman. Atribuciones: consulte a la autoridad.", "Exige antes o título Yachtman. Prerrogativas: ver a autoridade."))],
  "sources": [_RYA_ABROAD,
              ("SPF Mobilité et Transports — Brevet de navigation obligatoire", "https://mobilit.belgium.be/fr/navigation/navigation-de-plaisance/conducteur/brevet-de-navigation-obligatoire", False),
              ("FOD Mobiliteit — Beperkt en algemeen stuurbrevet", "https://mobilit.belgium.be/nl/scheepvaart/pleziervaart/bestuurder/overzicht-brevetten/beperkt-en-algemeen-stuurbrevet", False)]},

 {"id": "ch", "nom": T("Suisse", "Switzerland", "Schweiz", "Svizzera", "Suiza", "Suíça"), "statut": SEUIL,
  "court": T("plus de 15 m² de voilure", "sail area over 15 m²", "über 15 m² Segelfläche", "oltre 15 m² di vela", "más de 15 m² de vela", "mais de 15 m² de vela"),
  "regle": T("Sur les eaux suisses, permis obligatoire si la voilure dépasse 15 m² ou le moteur 6 kW. Lac de Constance : 12 m² et 4,4 kW. Léman : seuil moteur de 10 CV. Rhin supérieur : 3,68 kW. Les cantons délivrent les permis.",
             "On Swiss waters a licence is compulsory if the sail area exceeds 15 m² or the engine 6 kW. Lake Constance: 12 m² and 4.4 kW. Lake Geneva: engine threshold of 10 hp. Upper Rhine: 3.68 kW. Cantons issue the licences.",
             "Auf Schweizer Gewässern ist ein Ausweis Pflicht bei mehr als 15 m² Segelfläche oder mehr als 6 kW Motorleistung. Bodensee: 12 m² und 4,4 kW. Genfersee: Motorgrenze 10 PS. Hochrhein: 3,68 kW. Die Kantone stellen die Ausweise aus.",
             "Nelle acque svizzere il permesso è obbligatorio se la superficie velica supera 15 m² o il motore 6 kW. Lago di Costanza: 12 m² e 4,4 kW. Lemano: soglia motore di 10 CV. Alto Reno: 3,68 kW. Lo rilasciano i Cantoni.",
             "En aguas suizas el permiso es obligatorio si la vela supera 15 m² o el motor 6 kW. Lago de Constanza: 12 m² y 4,4 kW. Lemán: límite de motor de 10 CV. Alto Rin: 3,68 kW. Lo expiden los cantones.",
             "Nas águas suíças a carta é obrigatória se a área vélica exceder 15 m² ou o motor 6 kW. Lago de Constança: 12 m² e 4,4 kW. Lemano: limite de motor de 10 cv. Alto Reno: 3,68 kW. São os cantões que a emitem."),
  "titres": [
   ("Permis de conduire catégorie A / Schiffsführerausweis A", T("Bateaux à moteur au-dessus du seuil, eaux intérieures. Examens théorique et pratique.", "Motor boats above the threshold, inland waters. Theory and practical exams.", "Motorboote über der Grenze, Binnengewässer. Theorie- und Praxisprüfung.", "Barche a motore oltre soglia, acque interne. Esami teorico e pratico.", "Barcos a motor por encima del límite, aguas interiores. Examen teórico y práctico.", "Barcos a motor acima do limite, águas interiores. Exames teórico e prático.")),
   ("Permis de conduire catégorie D / Schiffsführerausweis D", T("Voiliers au-dessus du seuil, eaux intérieures. Examens théorique et pratique.", "Sailing boats above the threshold, inland waters. Theory and practical exams.", "Segelboote über der Grenze, Binnengewässer. Theorie- und Praxisprüfung.", "Barche a vela oltre soglia, acque interne. Esami teorico e pratico.", "Veleros por encima del límite, aguas interiores. Examen teórico y práctico.", "Veleiros acima do limite, águas interiores. Exames teórico e prático.")),
   ("Certificat suisse de conduite en mer / Hochseeausweis", T("Navigation côtière et en haute mer ; donne droit à la catégorie « eaux côtières » de l'ICC. Ne vaut pas sur les eaux intérieures suisses. Délivré par le CCS ou la SYA.", "Coastal and offshore sailing; entitles the holder to the “coastal waters” category of the ICC. Not valid on Swiss inland waters. Issued by CCS or SYA.", "Küsten- und Hochseefahrt; berechtigt zur ICC-Kategorie „Küstengewässer“. Gilt nicht auf Schweizer Binnengewässern. Ausgestellt von CCS oder SYA.", "Navigazione costiera e d'altura; dà diritto alla categoria «acque costiere» dell'ICC. Non vale nelle acque interne svizzere. Rilasciato da CCS o SYA.", "Navegación costera y de altura; da derecho a la categoría «aguas costeras» del ICC. No vale en aguas interiores suizas. Lo expiden CCS o SYA.", "Navegação costeira e de alto-mar; dá direito à categoria «águas costeiras» do ICC. Não vale nas águas interiores suíças. Emitido pelo CCS ou pela SYA."))],
  "sources": [("Office fédéral des transports (OFT) — Navigation de plaisance", "https://www.bav.admin.ch/fr/navigation-de-plaisance")]},

 {"id": "gb", "nom": T("Royaume-Uni", "United Kingdom", "Großbritannien", "Regno Unito", "Reino Unido", "Reino Unido"), "statut": NON,
  "court": T("moins de 24 m, plaisance privée", "under 24 m, private pleasure use", "unter 24 m, private Nutzung", "sotto 24 m, diporto privato", "menos de 24 m, recreo privado", "menos de 24 m, recreio privado"),
  "regle": T("Dans les eaux britanniques, aucun certificat n'est exigé pour barrer un bateau de plaisance privé de moins de 24 m. L'usage commercial, la radio VHF et la navigation à l'étranger suivent d'autres règles.",
             "In UK waters no certificate is required to skipper a private pleasure vessel under 24 m. Commercial use, VHF radio and boating abroad follow other rules.",
             "In britischen Gewässern ist für private Sportboote unter 24 m kein Befähigungsnachweis vorgeschrieben. Gewerbliche Nutzung, UKW-Funk und Fahrten im Ausland unterliegen anderen Regeln.",
             "Nelle acque britanniche non serve alcun certificato per condurre un'unità da diporto privata sotto i 24 m. Uso commerciale, radio VHF e navigazione all'estero seguono altre regole.",
             "En aguas británicas no se exige ningún certificado para patronear un barco de recreo privado de menos de 24 m. El uso comercial, la radio VHF y la navegación en el extranjero tienen otras reglas.",
             "Em águas britânicas não é exigido certificado para comandar um barco de recreio privado com menos de 24 m. O uso comercial, o rádio VHF e a navegação no estrangeiro têm outras regras."),
  "titres": [("RYA Day Skipper", FACULTATIF), ("RYA Yachtmaster (Coastal / Offshore / Ocean)", FACULTATIF),
             ("ICC — International Certificate of Competence", T("Délivré par la RYA au nom de l'État britannique (résolution 40 de la CEE-ONU) pour prouver sa compétence à l'étranger ; chaque pays décide de l'accepter.", "Issued by the RYA on behalf of the UK government (UNECE Resolution 40) as evidence of competence abroad; each country decides whether to accept it.", "Von der RYA im Auftrag des Staates ausgestellt (UNECE-Resolution 40) als Befähigungsnachweis im Ausland; jedes Land entscheidet über die Anerkennung.", "Rilasciato dalla RYA per conto dello Stato (risoluzione 40 UNECE) come prova di competenza all'estero; ogni Paese decide se accettarlo.", "Lo expide la RYA en nombre del Estado (resolución 40 de la CEPE) como prueba de competencia en el extranjero; cada país decide si lo acepta.", "Emitido pela RYA em nome do Estado (Resolução 40 da UNECE) como prova de competência no estrangeiro; cada país decide se o aceita.")),
             ("RYA Powerboat Level 2", FACULTATIF)],
  "sources": [_RYA_ABROAD, ("GOV.UK — Boatmasters' licence: check if you need one", "https://www.gov.uk/boatmasters-licence/check-if-you-need-a-licence")]},

 {"id": "ie", "nom": T("Irlande", "Ireland", "Irland", "Irlanda", "Irlanda", "Irlanda"), "statut": NON,
  "court": T("règles d'âge pour le moteur", "age rules for engines", "Altersregeln für Motoren", "limiti di età per il motore", "límites de edad para motor", "limites de idade para motor"),
  "regle": T("Aucun permis général pour la plaisance. Des règles d'âge existent : le chef de bord veille à ce qu'un moins de 12 ans ne conduise pas un bateau de plus de 3,7 kW (5 ch), ni un moins de 16 ans un jet-ski ou un bateau atteignant 17 nœuds.",
             "No general licence for pleasure boating. Age rules apply: the master or owner must take reasonable steps so that no one under 12 operates a craft over 3.7 kW (5 hp), and no one under 16 a personal watercraft or a craft capable of 17 knots.",
             "Kein allgemeiner Führerschein für die Freizeitschifffahrt. Es gibt Altersregeln: Unter 12 Jahren soll niemand ein Boot über 3,7 kW (5 PS) führen, unter 16 niemand ein Wassermotorrad oder ein Boot, das 17 Knoten erreicht.",
             "Nessuna patente generale per il diporto. Ci sono limiti di età: il comandante deve evitare che un minore di 12 anni conduca unità oltre 3,7 kW (5 CV) e un minore di 16 una moto d'acqua o un'unità da 17 nodi.",
             "No hay permiso general para el recreo. Existen límites de edad: el patrón debe evitar que un menor de 12 años gobierne un barco de más de 3,7 kW (5 CV) y un menor de 16 una moto náutica o un barco capaz de 17 nudos.",
             "Não há carta geral para o recreio. Há limites de idade: o responsável deve impedir que um menor de 12 anos conduza uma embarcação com mais de 3,7 kW (5 cv) e um menor de 16 uma mota de água ou um barco capaz de 17 nós."),
  "titres": [("Irish Sailing National Powerboat Certificate", FACULTATIF),
             ("ICC — International Certificate of Competence", T("Les certificats d'Irish Sailing peuvent servir à demander un ICC pour l'étranger ; chaque pays décide de l'accepter.", "Irish Sailing certificates can be used to apply for an ICC for use abroad; each country decides whether to accept it.", "Mit Zertifikaten von Irish Sailing kann man ein ICC fürs Ausland beantragen; jedes Land entscheidet über die Anerkennung.", "I certificati di Irish Sailing possono servire a richiedere un ICC per l'estero; ogni Paese decide se accettarlo.", "Los certificados de Irish Sailing permiten solicitar un ICC para el extranjero; cada país decide si lo acepta.", "Os certificados da Irish Sailing permitem pedir um ICC para o estrangeiro; cada país decide se o aceita."))],
  "sources": [("S.I. No. 259/2004, regulation 4", "https://www.irishstatutebook.ie/2004/en/si/0259.html"),
              ("Department of Transport — Code of Practice for the Safe Operation of Recreational Craft", "https://www.gov.ie/en/department-of-transport/publications/code-of-practice-for-the-safe-operation-of-recreational-craft/", False),
              _RYA_ABROAD]},
]

RADIO = [
 ("SRC", T("Short Range Certificate : VHF avec appel sélectif numérique (courte portée).", "Short Range Certificate: VHF with digital selective calling.", "Short Range Certificate: UKW mit DSC (Nahbereich).", "Short Range Certificate: VHF con chiamata selettiva digitale (corto raggio).", "Short Range Certificate: VHF con llamada selectiva digital (corto alcance).", "Short Range Certificate: VHF com chamada seletiva digital (curto alcance).")),
 ("CRR / UBI", T("Radiotéléphonie VHF : CRR en France, UBI pour les voies navigables intérieures en Allemagne.", "VHF radiotelephony: CRR in France, UBI for inland waterways in Germany.", "UKW-Sprechfunk: CRR in Frankreich, UBI für Binnenschifffahrtsfunk in Deutschland.", "Radiotelefonia VHF: CRR in Francia, UBI per le acque interne in Germania.", "Radiotelefonía VHF: CRR en Francia, UBI para vías interiores en Alemania.", "Radiotelefonia VHF: CRR em França, UBI para vias interiores na Alemanha.")),
 ("LRC", T("Long Range Certificate : radio à longue portée.", "Long Range Certificate: long-range radio.", "Long Range Certificate: Weitverkehrsfunk.", "Long Range Certificate: radio a lungo raggio.", "Long Range Certificate: radio de largo alcance.", "Long Range Certificate: rádio de longo alcance.")),
 ("ROC / GOC", T("Certificats d'opérateur du SMDSM, restreint et général.", "GMDSS Restricted and General Operator's Certificates.", "GMDSS-Betriebszeugnisse, beschränkt und allgemein.", "Certificati di operatore GMDSS, limitato e generale.", "Certificados de operador del SMSSM, restringido y general.", "Certificados de operador GMDSS, restrito e geral.")),
]

CSS = """<style>
:root{--ivoire:#eef3f7;--doux:#a9bccd;--rouge:#e23a3e;--trait:#27425b;--carte:#0e2338}
body{margin:0;background:#0a1a2b;color:var(--ivoire);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:62rem;margin:0 auto;padding:1rem 1rem 3rem;box-sizing:border-box;width:100%}
h1{font-size:1.6rem;line-height:1.25}h2{font-size:1.25rem;margin:2.2rem 0 .6rem;border-bottom:1px solid var(--rouge);padding-bottom:.3rem}
h3{font-size:.95rem;margin:1.1rem 0 .3rem}
main a{color:var(--ivoire);text-underline-offset:3px}
.chapo,.avert{color:var(--doux)}
.langues-p,.sommaire{display:flex;flex-wrap:wrap;gap:.3rem .9rem;list-style:none;padding:0}
.langues-p a,.sommaire a{display:inline-block;padding:.5rem 0}
.langues-p a[aria-current]{font-weight:700;text-decoration-color:var(--rouge)}
.statut{display:inline-block;border:1px solid var(--rouge);padding:.1rem .55rem;font-size:.85rem;font-weight:700}
table{width:100%;border-collapse:collapse;font-size:.95rem}
th{text-align:left;font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--doux);border-bottom:1px solid var(--rouge);padding:.45rem}
td{border-bottom:1px solid var(--trait);padding:.55rem .45rem;vertical-align:top}
.fiche{margin:1.6rem 0;border-left:3px solid var(--rouge);padding-left:.8rem}.fiche h3{font-size:1.1rem;margin:0 0 .2rem}
.fiche dt{font-weight:700;margin-top:.6rem}.fiche dd{margin:.1rem 0 0}.fiche table{margin-top:.6rem}
.src{font-size:.85rem;color:var(--doux)}.src ul{margin:.2rem 0;padding-left:1.1rem}.src a{overflow-wrap:anywhere}
@media (max-width:640px){thead{display:none}table,tbody,tr,td{display:block}
tr{background:var(--carte);border-left:3px solid var(--rouge);margin:0 0 .7rem;padding:.3rem 0}
td{border:0;padding:.25rem .7rem}td::before{content:attr(data-l);display:block;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--doux)}}
</style>"""


def nb_titres() -> int:
    return sum(len(p["titres"]) for p in PAYS)


def _table(entetes: list[str], lignes: list[list[str]]) -> str:
    """Les cellules arrivent déjà échappées."""
    th = "".join(f"<th>{H.escape(x)}</th>" for x in entetes)
    tr = "".join("<tr>" + "".join(f'<td data-l="{H.escape(e, quote=True)}">{c}</td>' for e, c in zip(entetes, l)) + "</tr>"
                 for l in lignes)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"


def _fiche(f: dict, l: str) -> str:
    """Une fiche : émetteur, partie écrite, épreuve, pratique à part, sources datées."""
    e = lambda x: H.escape(x, quote=True)
    v = lambda x: e(x[l] if isinstance(x, dict) else x)
    rub = "".join(f"<dt>{v(t)}</dt><dd>{v(f[k])}</dd>" for t, k in
                  ((PV.ECRIT, "ecrit"), (PV.EPREUVE, "epreuve"), (PV.PRATIQUE, "pratique")) if f[k])
    var = _table([PV.VARIANTE[l], PV.EPREUVE[l]], [[f"<strong>{v(n)}</strong>", v(t)] for n, t in PV.VARIANTES]) \
        if f.get("variantes") else ""
    src = "".join(f'<li><a href="{e(a)}" rel="noopener">{e(n)}</a></li>' for n, a in f["sources"])
    return (f'<article class="fiche" id="cert-{f["id"]}"><h3>{v(f["nom"])}</h3><p>{v(PV.EMETTEUR)} : {v(f["em"])}</p>'
            f'<dl>{rub}</dl>{var}<div class="src"><p>{v(PV.SOURCES)}</p><ul>{src}</ul></div></article>')


def _certificats(l: str) -> str:
    e = lambda x: H.escape(x, quote=True)
    liens = "".join(f'<li><a href="#cert-{f["id"]}">{e(f["nom"][l] if isinstance(f["nom"], dict) else f["nom"])}</a></li>'
                    for f in PV.FICHES)
    return (f'<section id="certificats"><h2>{e(PV.TITRE[l])}</h2><p>{e(PV.CHAPO[l])}</p>'
            f'<p><strong>{e(PV.AVERT[l])}</strong></p><ul class="sommaire">{liens}</ul>'
            + "".join(_fiche(f, l) for f in PV.FICHES) + "</section>")


def page(l: str) -> str:
    import jsonld
    import site_blocks
    e = lambda x: H.escape(x, quote=True)
    u = lambda k: UI[k][l]
    nom, titre, desc = fichier(l), u("titre"), u("desc")
    url = BASE + nom
    alternates = "".join(f'<link rel="alternate" hreflang="{x}" href="{BASE}{fichier(x)}">' for x in LANGS)
    alternates += f'<link rel="alternate" hreflang="x-default" href="{BASE}{fichier("fr")}">'
    social = jsonld.social(nom, titre, desc).replace('content="fr_FR"', f'content="{LOCALE[l]}"')
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": titre, "description": desc, "url": url,
          "inLanguage": l, "isPartOf": {"@type": "WebSite", "name": "Sailing More", "url": BASE}}
    # Langue fixe : la page n'a qu'un jeu de textes. `sm-langue-fixe` dit à accueil_site de ne pas y poser
    # le détecteur commun, qui mettrait lang="fr" sur la page allemande.
    detecteur = (f'<meta name="sm-langue-fixe" content="{l}"><script>(function(){{window.smLangue=function(){{return "{l}"}};'
                 f'document.documentElement.setAttribute("data-sm-langue","{l}")}})();</script>')
    h = [f'<!doctype html><html lang="{l}"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width,initial-scale=1">' + detecteur
         + f'<title>{e(titre)}</title><meta name="description" content="{e(desc)}">'
         f'<link rel="canonical" href="{url}">{alternates}{social}'
         '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>"
         + CSS + "</head><body>",
         site_blocks.barre_autonome(nom, [], False), "<main>"]
    # `id="lng-sel"` : accueil_site n'ajoute alors pas de second sélecteur de langue.
    h.append(f'<nav id="lng-sel" aria-label="{e(u("langues"))}"><ul class="langues-p">' + "".join(
        f'<li><a href="{fichier(x)}" hreflang="{x}" lang="{x}"{" aria-current=" + chr(34) + "page" + chr(34) if x == l else ""}>'
        f'{site_blocks.NOMS_LANGUES[x]}</a></li>' for x in LANGS) + "</ul></nav>")
    h.append(f'<h1>{e(titre)}</h1><p class="chapo">{e(u("chapo"))}</p><p class="avert">{e(u("avert"))}</p>')
    h.append(f'<h2>{e(u("resume"))}</h2>' + _table(
        [u("pays"), u("regle"), u("nb")],
        [[f'<a href="#{p["id"]}">{e(p["nom"][l])}</a>', f'<strong>{e(p["statut"][l])}</strong> — {e(p["court"][l])}',
          str(len(p["titres"]))] for p in PAYS]))
    for p in PAYS:
        h.append(f'<section id="{p["id"]}"><h2>{e(p["nom"][l])}</h2>'
                 f'<p><span class="statut">{e(u("regle"))} : {e(p["statut"][l])}</span></p><p>{e(p["regle"][l])}</p>')
        h.append(_table([u("titre_col"), u("permet")],
                        [[f"<strong>{e(n)}</strong>", e(t[l])] for n, t in p["titres"]]))
        h.append(f'<div class="src"><h3>{e(u("sources"))} ({e(u("consulte"))})</h3><ul>' + "".join(
            f'<li><a href="{e(a)}" rel="noopener">{e(n)}</a>{" — " + e(u("non_relue")) if lu else ""}</li>'
            for n, a, lu in ((x[0], x[1], len(x) > 2) for x in p["sources"])) + "</ul></div></section>")
    h.append(_certificats(l))
    h.append(f'<section id="radio"><h2>{e(u("radio"))}</h2><p>{e(u("radio_chapo"))}</p>' + _table(
        [u("titre_col"), u("contenu")], [[f"<strong>{e(n)}</strong>", e(t[l])] for n, t in RADIO]) + "</section>")
    cible = "cours.html" if l == "fr" else f"cours-{l}.html"
    h.append(f'<p><a href="{cible}">{e(u("cours"))} →</a></p></main></body></html>\n')
    return "".join(h)


def ecrire_page(dossier: Path = SITE) -> str:
    # Les comptes arrêtés par Nicolas : un écart arrête l'écriture au lieu de publier une page fausse.
    n, v = nb_titres(), len(PV.FICHES)
    if (len(PAYS), n, v, len(RADIO)) != (9, 39, 14, 4):
        raise ValueError(f"comptes faux : {len(PAYS)} pays, {n} titres, {v} fiches de certificats, {len(RADIO)} radio")
    # Une fiche sans une de ses langues ou sans source arrête l'écriture.
    for f in PV.FICHES:
        textes = [f[k] for k in ("nom", "em", "ecrit", "epreuve", "pratique") if isinstance(f[k], dict)]
        if not f["sources"] or any(set(t) != set(LANGS) or not all(t.values()) for t in textes):
            raise ValueError(f"fiche incomplète : {f['id']}")
    for l in LANGS:
        (dossier / fichier(l)).write_text(page(l), encoding="utf-8")
    return f"{len(LANGS)} pages · {len(PAYS)} pays · {n} titres · {v} fiches de certificats volontaires"


if __name__ == "__main__":
    print(ecrire_page())
