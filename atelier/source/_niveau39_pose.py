"""Passe 39 : pose niveau, offre par offre, d'apres ce que la PAGE de l'offre dit (lue le 29/11/2026).
Cle = indice dans stages.json['offres'] ; jamais d'ecrasement d'un niveau deja present.
T=tous_niveaux (la page accueille explicitement tous les niveaux / debutant a avance),
D=debutant, I=intermediaire, C=confirme. Motif en commentaire = phrase/section de la page."""
import json, os, shutil, collections
P = 'projets/sailingmore/stages.json'
if not os.path.exists(P + '.bak-avant-39'):
    shutil.copy(P, P + '.bak-avant-39')
d = json.load(open(P + '.bak-avant-39', encoding='utf-8'))
L = d['offres']
N = {'T': 'tous_niveaux', 'D': 'debutant', 'I': 'intermediaire', 'C': 'confirme'}
R = {
 22: 'T',   # de « beginners ... no prior experience » a « Coastal Skipper, experienced sailors »
 30: 'I',   # « Level Intermediate »
 44: 'D',   # « Level Beginners — no previous knowledge »
 52: 'T', 88: 'T', 99: 'T', 432: 'T',  # aquavitesse / de Bird : « beginnende of gevorderde zeilers »
 81: 'T',   # « basic, intermediate and advanced levels »
 156: 'T',  # iniciacio/principiants + perfeccionament
 218: 'T', 219: 'T',  # « from beginner to qualified skipper » / « All Levels »
 272: 'T',  # « suitable for novice and experienced sailors »
 275: 'T', 277: 'T', 280: 'T', 282: 'T', 284: 'T',  # Tip Top : « geschikt voor iedereen », « geen ervaring? geen probleem »
 303: 'T', 304: 'T', 299: 'T',  # « zeilervaring niet noodzakelijk » + gevorderden ; « met en zonder ervaring »
 342: 'T', 340: 'T', 351: 'T',  # ultra-sailing : Competent Crew -> Coastal Navigator, discover + experienced
 402: 'T', 421: 'T',   # « beginner ... of gevorderde » ; « zeilers van alle niveaus »
 425: 'I',  # CEVNI : « Must hold an ICC »
 427: 'D',  # « Required experience None »
 431: 'I', 193: 'I',  # Pflicht : Sportbootfuehrerschein
 434: 'I',  # « Nicht fuer Neulinge. Der Kurs baut auf Vorkenntnissen auf »
 440: 'D',  # « No prior radio experience needed »
 443: 'T', 444: 'T', 448: 'T',  # iSail : beginner of gevorderd / NWD1 a 4
 466: 'I',  # Voraussetzung SBF Binnen Motor oder See
 467: 'I',  # « Segelgrundlagen sind noetig »
 477: 'I',  # « Nivel de acceso: medio »
 479: 'I',  # Voraussetzung Grundkurs
 475: 'T',  # « Ideaal voor iedereen »
 400: 'T',  # « Anfaenger oder Fortgeschrittener »
 463: 'D',  # « Nivel Basico » (Grado 1)
 200: 'T',  # Grado 1 Basico / Grado 2 ...
 526: 'I',  # SKS : Besitz SBF-See + 300 sm
 547: 'C',  # SSS : Besitz SBF-See + 1000 sm
 488: 'T', 495: 'T', 508: 'T', 553: 'T', 566: 'T', 573: 'T', 580: 'T', 599: 'T', 610: 'T',  # Soleil : « aperto a tutti, nessun prerequisito »
 538: 'T',  # « debutants complets ... loueurs depuis des annees »
 546: 'T',  # Anfaenger-, Fortgeschrittenen-, Pruefungsschulung
 616: 'D',  # « needs no licence and no experience »
 636: 'I', 645: 'I', 618: 'I', 629: 'I',  # Grundkenntnisse / Kat. D requis / theorie bestanden
 211: 'T',  # Schnupperkurs -> Grundkurs -> Scheine
 148: 'T',  # RYA Scheme Progression Route : beginners ... jusqu'a Yachtmaster
 335: 'T',  # « All Levels — complete beginner or budding instructor »
 453: 'T',  # Iniciacion, Bautismo, niveles
 80: 'T',   # Base / Intermedio / Avanzato
 442: 'I',  # SRC exam : « Completion of SRC online course »
 133: 'T',  # Oltremare : percorso livelli 1 a 4
 135: 'D',  # « 1 LIVELLO / START & CREW »
 109: 'T',  # « zowel voor beginners als voor gevorderden »
 332: 'T',  # « weekend taster courses for beginners ... something for everyone »
 382: 'T', 383: 'T', 381: 'T',  # Sailing Virgins : « complete beginners through intermediate » ; « All Levels »
 385: 'C',  # exVirgins : « experienced sailors »
 470: 'D', 471: 'D', 476: 'D', 574: 'D',  # UKSA : « no prerequisites » / « No prior experience »
 474: 'T',  # PWC : « new to watersports ... also plenty of experience »
 516: 'I', 517: 'I',  # prerequis : RYA Powerboat Level 2
 570: 'I',  # prerequis : PST STCW
 590: 'C',  # prerequis : certificat de competence pont/machine
 594: 'I',  # EDH : prerequis certification + experience
 606: 'I', 607: 'C',  # AEC1 ; AEC2 exige AEC1
 323: 'C',  # SSO : 12 mois de service en mer
 647: 'T',  # semaines debutant (ASA 101) a avance (ASA 105/106)
 653: 'D',  # « No prior sailing experience is needed »
}
n = collections.Counter(); sauts = 0
for i, k in R.items():
    e = L[i]
    if e.get('niveau') or e.get('hors_offre'):
        sauts += 1; print('saute', i, e.get('titre')); continue
    e['niveau'] = N[k]; n[N[k]] += 1
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(dict(n), 'sautes', sauts, 'reste vide', sum(1 for e in L if not e.get('niveau')))
