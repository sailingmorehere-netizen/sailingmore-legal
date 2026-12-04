# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Textes des ports et des stories (tâche 42). Ordre des colonnes partout : en | de | it | es | pt."""

LG = ["en", "de", "it", "es", "pt"]


def _t(bloc: str) -> dict:
    out = {}
    for ligne in bloc.strip("\n").split("\n"):
        c = ligne.split("|")
        assert len(c) == 6, ligne
        out[c[0]] = c[1:]
    return out


# Chaînes exactes : clé = texte français tel qu'affiché (blancs réduits à une espace).
FIXES = _t("""
Sailing More · Ports du monde|Sailing More · Ports of the world|Sailing More · Häfen der Welt|Sailing More · Porti del mondo|Sailing More · Puertos del mundo|Sailing More · Portos do mundo
Accueil|Home|Startseite|Home|Inicio|Início
Ports|Ports|Häfen|Porti|Puertos|Portos
Fiches|Port guides|Hafenseiten|Schede|Fichas|Fichas
› Fiches|› Port guides|› Hafenseiten|› Schede|› Fichas|› Fichas
ce port|this port|dieser Hafen|questo porto|este puerto|este porto
carburant|fuel|Treibstoff|carburante|combustible|combustível
eau|water|Wasser|acqua|agua|água
cale|slipway|Slipanlage|scivolo|rampa|rampa
accastillage|chandlery|Bootszubehör|forniture nautiche|efectos navales|loja náutica
courses|groceries|Einkauf|spesa|compras|compras
plage|beach|Strand|spiaggia|playa|praia
eau potable|drinking water|Trinkwasser|acqua potabile|agua potable|água potável
autres ports|other ports|andere Häfen|altri porti|otros puertos|outros portos
Itinéraire|Directions|Route|Indicazioni|Cómo llegar|Direções
Informations|Information|Informationen|Informazioni|Información|Informações
Autour du port|Around the port|Rund um den Hafen|Nei dintorni del porto|Alrededor del puerto|Em redor do porto
Ports les plus proches|Nearest ports|Nächstgelegene Häfen|Porti più vicini|Puertos más cercanos|Portos mais próximos
Autres ports à proximité|Other ports nearby|Weitere Häfen in der Nähe|Altri porti nelle vicinanze|Otros puertos cercanos|Outros portos próximos
Se repérer|Location|Lage|Posizione|Ubicación|Localização
Carte du port|Port map|Hafenkarte|Mappa del porto|Mapa del puerto|Mapa do porto
Ouvrir la carte en grand|Open the full map|Karte groß öffnen|Apri la mappa grande|Abrir el mapa grande|Abrir o mapa ampliado
Objet d'origine|Source record|Ursprungsobjekt|Oggetto di origine|Objeto de origen|Objeto de origem
Objet OpenStreetMap d'origine|Original OpenStreetMap object|Ursprüngliches OpenStreetMap-Objekt|Oggetto OpenStreetMap di origine|Objeto original de OpenStreetMap|Objeto original do OpenStreetMap
Signalez-la|Report it|Melden Sie ihn|Segnalalo|Avísenos|Comunique-o
Signalez-la.|Report it.|Melden Sie ihn.|Segnalalo.|Avísenos.|Comunique-o.
Une erreur ?|Found a mistake?|Ein Fehler?|Un errore?|¿Un error?|Um erro?
· Une erreur ?|· Found a mistake?|· Ein Fehler?|· Un errore?|· ¿Un error?|· Um erro?
La source ne décrit pas le port lui-même. Ce qu'on trouve autour est plus bas.|The source does not describe the port itself. What can be found nearby is listed below.|Die Quelle beschreibt den Hafen selbst nicht. Was es in der Umgebung gibt, steht weiter unten.|La fonte non descrive il porto in sé. Più in basso c'è ciò che si trova nei dintorni.|La fuente no describe el puerto en sí. Más abajo figura lo que hay alrededor.|A fonte não descreve o porto em si. Mais abaixo está o que se encontra em redor.
Rien d'autre que la position n'est documenté pour ce lieu dans notre source.|Our source documents nothing but the position of this place.|Unsere Quelle verzeichnet für diesen Ort nur die Position.|La nostra fonte riporta solo la posizione di questo luogo.|Nuestra fuente solo documenta la posición de este lugar.|A nossa fonte documenta apenas a posição deste local.
Aucun autre port nommé dans un rayon utile.|No other named port within a useful radius.|Kein weiterer benannter Hafen in sinnvoller Entfernung.|Nessun altro porto con nome in un raggio utile.|No hay otro puerto con nombre en un radio útil.|Nenhum outro porto com nome num raio útil.
Carburant|Fuel|Treibstoff|Carburante|Combustible|Combustível
Point d'eau|Water point|Wasserstelle|Punto acqua|Punto de agua|Ponto de água
Cale de mise à l'eau|Slipway|Slipanlage|Scivolo di alaggio|Rampa de botadura|Rampa de acesso à água
Shipchandler|Ship chandler|Bootsausrüster|Forniture nautiche|Efectos navales|Loja náutica
Supermarché|Supermarket|Supermarkt|Supermercato|Supermercado|Supermercado
Plage|Beach|Strand|Spiaggia|Playa|Praia
Type de mouillage|Mooring type|Art der Festmachemöglichkeit|Tipo di ormeggio|Tipo de fondeo|Tipo de amarração
Amarrage|Mooring|Liegeplatzart|Ormeggio|Amarre|Atracação
Capacité annoncée|Stated capacity|Angegebene Kapazität|Capacità dichiarata|Capacidad anunciada|Capacidade anunciada
Places|Berths|Liegeplätze|Posti barca|Amarres|Lugares
Places (EMODnet)|Berths (EMODnet)|Liegeplätze (EMODnet)|Posti barca (EMODnet)|Amarres (EMODnet)|Lugares (EMODnet)
Tirant d'eau maximal|Maximum draught|Maximaler Tiefgang|Pescaggio massimo|Calado máximo|Calado máximo
Profondeur|Depth|Wassertiefe|Profondità|Profundidad|Profundidade
Canal VHF|VHF channel|UKW-Kanal|Canale VHF|Canal VHF|Canal VHF
Téléphone|Phone|Telefon|Telefono|Teléfono|Telefone
Courriel|Email|E-Mail|Email|Correo electrónico|Email
Site web|Website|Website|Sito web|Sitio web|Site
Exploitant|Operator|Betreiber|Gestore|Gestor|Operador
Horaires|Opening hours|Öffnungszeiten|Orari|Horario|Horário
Payant|Fee|Gebührenpflichtig|A pagamento|De pago|Pago
Accès|Access|Zugang|Accesso|Acceso|Acesso
Électricité|Electricity|Strom|Elettricità|Electricidad|Eletricidade
Eau|Water|Wasser|Acqua|Agua|Água
Eau potable|Drinking water|Trinkwasser|Acqua potabile|Agua potable|Água potável
Gazole|Diesel|Diesel|Gasolio|Gasóleo|Gasóleo
Essence|Petrol|Benzin|Benzina|Gasolina|Gasolina
Vidange eaux noires|Pump-out station|Fäkalienabsaugung|Svuotamento acque nere|Vaciado de aguas negras|Descarga de águas negras
Douches|Showers|Duschen|Docce|Duchas|Duches
Toilettes|Toilets|Toiletten|Servizi igienici|Aseos|Casas de banho
Laverie|Laundry|Wäscherei|Lavanderia|Lavandería|Lavandaria
Internet|Internet|Internet|Internet|Internet|Internet
Rampe|Ramp|Rampe|Rampa|Rampa|Rampa
Réparation|Repairs|Reparatur|Riparazioni|Reparaciones|Reparações
Grue|Crane|Kran|Gru|Grúa|Grua
Abri|Shelter|Schutz|Riparo|Abrigo|Abrigo
Surface|Surface|Belag|Superficie|Superficie|Superfície
Adresse|Address|Adresse|Indirizzo|Dirección|Morada
Commune|Town|Gemeinde|Comune|Municipio|Município
Code postal|Postcode|Postleitzahl|Codice postale|Código postal|Código postal
Description|Description|Beschreibung|Descrizione|Descripción|Descrição
Usage|Use|Nutzung|Uso|Uso|Utilização
Catégorie de havre|Harbour category|Hafenkategorie|Categoria di porto|Categoría de puerto|Categoria de porto
oui|yes|ja|sì|sí|sim
visiteurs|visitors|Gäste|ospiti|visitantes|visitantes
guests|visitors|Gäste|ospiti|visitantes|visitantes
privé|private|privat|privato|privado|privado
public|public|öffentlich|pubblico|público|público
commercial|commercial|gewerblich|commerciale|comercial|comercial
cruise|cruise ships|Kreuzfahrtschiffe|navi da crociera|cruceros|navios de cruzeiro
ferry|ferry|Fähre|traghetto|transbordador|ferry
waiting|waiting berth|Warteliegeplatz|ormeggio di attesa|amarre de espera|amarração de espera
customers|customers only|nur für Kunden|solo clienti|solo clientes|apenas clientes
permissive|tolerated|geduldet|tollerato|tolerado|tolerado
permit|permit required|nur mit Genehmigung|con permesso|con permiso|com autorização
restricted|restricted|eingeschränkt|limitato|restringido|restrito
destination|destination traffic|nur Anlieger|solo per chi vi è diretto|solo con destino aquí|apenas com destino ao local
residents|residents|Anwohner|residenti|residentes|residentes
corps-mort fixe|fixed mooring post|fester Dalben|palo di ormeggio fisso|duque de alba|poste de amarração fixo
corps-mort|mooring|Mooring|gavitello|boya de amarre|poita
bouée|buoy|Boje|boa|boya|boia
pieu|pile|Pfahl|palo|pilote|estaca
post|post|Pfosten|palo|poste|poste
bollard|bollard|Poller|bitta|bolardo|cabeço
chaîne|chain|Kette|catena|cadena|corrente
wall|quay wall|Kaimauer|banchina|muelle|cais
havre|harbour|Hafen|porto riparato|puerto|porto de abrigo
canal|canal|Kanal|canale|canal|canal
basin|basin|Hafenbecken|bacino|dársena|bacia
river|river|Fluss|fiume|río|rio
lake|lake|See|lago|lago|lago
moat|moat|Wassergraben|fossato|foso|fosso
bay|bay|Bucht|baia|bahía|baía
pond|pond|Teich|stagno|estanque|lagoa
wlan|Wi-Fi|WLAN|Wi-Fi|Wi-Fi|Wi-Fi
wired|wired|kabelgebunden|via cavo|por cable|por cabo
fee|paid|kostenpflichtig|a pagamento|de pago|pago
concrete|concrete|Beton|cemento|hormigón|betão
wood|wood|Holz|legno|madera|madeira
paved|paved|befestigt|pavimentato|pavimentado|pavimentado
asphalt|asphalt|Asphalt|asfalto|asfalto|asfalto
gravel|gravel|Schotter|ghiaia|grava|cascalho
metal|metal|Metall|metallo|metal|metal
rubber|rubber|Gummi|gomma|goma|borracha
terminal de ferry|ferry terminal|Fährterminal|terminal traghetti|terminal de transbordadores|terminal de ferry
terminal ferry|ferry terminal|Fährterminal|terminal traghetti|terminal de transbordadores|terminal de ferry
pêche|fishing|Fischerei|pesca|pesca|pesca
mouillage|anchorage|Ankerplatz|ancoraggio|fondeadero|fundeadouro
place|berth|Liegeplatz|posto|amarre|lugar
petite plaisance|small craft|Kleinboote|piccole imbarcazioni|embarcaciones pequeñas|pequenas embarcações
sport|sport|Sport|sport|deporte|desporto
port de plaisance|marina|Yachthafen|porto turistico|puerto deportivo|marina
port|port|Hafen|porto|puerto|porto
zone de mouillage|anchorage area|Ankergebiet|zona di ancoraggio|zona de fondeo|zona de fundeadouro
poste d'amarrage|mooring berth|Anlegeplatz|posto di ormeggio|puesto de amarre|posto de amarração
poste d’amarrage|mooring berth|Anlegeplatz|posto di ormeggio|puesto de amarre|posto de amarração
place de port|harbour berth|Hafenliegeplatz|posto barca|amarre de puerto|lugar no porto
lieu-dit portuaire|harbour locality|Hafenstelle|località portuale|paraje portuario|local portuário
installation portuaire|harbour facility|Hafenanlage|installazione portuale|instalación portuaria|instalação portuária
port de pêche|fishing port|Fischereihafen|porto peschereccio|puerto pesquero|porto de pesca
harbour_basin|harbour basin|Hafenbecken|bacino portuale|dársena|doca
bassin|dock|Hafenbecken|bacino|dársena|doca
embarcadère|landing stage|Anleger|imbarcadero|embarcadero|embarcadouro
chantier naval|boatyard|Werft|cantiere navale|astillero|estaleiro
cale de mise à l’eau|slipway|Slipanlage|scivolo di alaggio|rampa de botadura|rampa de acesso à água
Port de plaisance|Marina|Yachthafen|Porto turistico|Puerto deportivo|Marina
Port|Port|Hafen|Porto|Puerto|Porto
Havre|Harbour|Naturhafen|Porto riparato|Puerto de abrigo|Porto de abrigo
Mouillage|Anchorage|Ankerplatz|Ancoraggio|Fondeadero|Fundeadouro
Zone de mouillage|Anchorage area|Ankergebiet|Zona di ancoraggio|Zona de fondeo|Zona de fundeadouro
Corps-mort|Mooring|Mooring|Gavitello|Boya de amarre|Poita
Poste d'amarrage|Mooring berth|Anlegeplatz|Posto di ormeggio|Puesto de amarre|Posto de amarração
Place de port|Harbour berth|Hafenliegeplatz|Posto barca|Amarre de puerto|Lugar no porto
Lieu-dit portuaire|Harbour locality|Hafenstelle|Località portuale|Paraje portuario|Local portuário
Installation portuaire|Harbour facility|Hafenanlage|Installazione portuale|Instalación portuaria|Instalação portuária
Port de pêche|Fishing port|Fischereihafen|Porto peschereccio|Puerto pesquero|Porto de pesca
Harbour_basin|Harbour basin|Hafenbecken|Bacino portuale|Dársena|Doca
Fiches de ports par pays — Sailing More|Port guides by country — Sailing More|Hafenseiten nach Ländern — Sailing More|Schede dei porti per paese — Sailing More|Fichas de puertos por país — Sailing More|Fichas de portos por país — Sailing More
Fiches de ports|Port guides|Hafenseiten|Schede dei porti|Fichas de puertos|Fichas de portos
Plan B d'escale|Plan B port of refuge|Plan B: Ausweichhafen|Piano B per lo scalo|Plan B de escala|Plano B de escala
: votre position, votre tirant d'eau, votre rayon — les ports atteignables avec cap et heure d'arrivée.|: your position, your draught, your radius — the ports within reach, with bearing and arrival time.|: Ihre Position, Ihr Tiefgang, Ihr Radius — die erreichbaren Häfen mit Kurs und Ankunftszeit.|: la tua posizione, il tuo pescaggio, il tuo raggio — i porti raggiungibili con rotta e ora di arrivo.|: su posición, su calado, su radio — los puertos alcanzables con rumbo y hora de llegada.|: a sua posição, o seu calado, o seu raio — os portos ao alcance, com rumo e hora de chegada.
Source : OpenStreetMap et EMODnet.|Source: OpenStreetMap and EMODnet.|Quelle: OpenStreetMap und EMODnet.|Fonte: OpenStreetMap ed EMODnet.|Fuente: OpenStreetMap y EMODnet.|Fonte: OpenStreetMap e EMODnet.
Ports du monde|Ports of the world|Häfen der Welt|Porti del mondo|Puertos del mundo|Portos do mundo
Trouver un port|Find a port|Einen Hafen finden|Trova un porto|Buscar un puerto|Encontrar um porto
Nom d'un port (ex. Split, Bonifacio)|Port name (e.g. Split, Bonifacio)|Hafenname (z. B. Split, Bonifacio)|Nome di un porto (es. Split, Bonifacio)|Nombre de un puerto (p. ej. Split, Bonifacio)|Nome de um porto (ex. Split, Bonifacio)
Nom du port|Port name|Hafenname|Nome del porto|Nombre del puerto|Nome do porto
Pays|Country|Land|Paese|País|País
Tous les pays|All countries|Alle Länder|Tutti i paesi|Todos los países|Todos os países
Me localiser|Locate me|Meinen Standort finden|Trova la mia posizione|Localizarme|Localizar-me
Type|Type|Typ|Tipo|Tipo|Tipo
Tous types|All types|Alle Typen|Tutti i tipi|Todos los tipos|Todos os tipos
Ce que montre la carte|What the map shows|Was die Karte zeigt|Cosa mostra la mappa|Qué muestra el mapa|O que o mapa mostra
Fonds et noms|Seabed|Meeresboden|Fondali|Fondos marinos|Fundos marinhos
Carte des ports : chaque point est un port|Port map: each dot is a port|Hafenkarte: jeder Punkt ist ein Hafen|Mappa dei porti: ogni punto è un porto|Mapa de puertos: cada punto es un puerto|Mapa de portos: cada ponto é um porto
Vue entière|Full view|Gesamtansicht|Vista intera|Vista completa|Vista completa
Molette ou pincer pour zoomer · glisser pour se déplacer · double-clic pour rapprocher · cliquez un point pour sa fiche|Scroll or pinch to zoom · drag to move · double-click to zoom in · click a dot for its details|Mausrad oder Fingergeste zum Zoomen · Ziehen zum Verschieben · Doppelklick zum Vergrößern · Punkt anklicken für Details|Rotellina o pizzico per lo zoom · trascina per spostarti · doppio clic per avvicinare · clicca un punto per la sua scheda|Rueda o pellizco para el zoom · arrastre para desplazarse · doble clic para acercar · pulse un punto para ver su ficha|Roda ou gesto de pinça para ampliar · arraste para mover · duplo clique para aproximar · clique num ponto para ver a ficha
Fermer|Close|Schließen|Chiudi|Cerrar|Fechar
Voir plus|Show more|Mehr anzeigen|Mostra altro|Ver más|Ver mais
Distance entre deux ports|Distance between two ports|Entfernung zwischen zwei Häfen|Distanza tra due porti|Distancia entre dos puertos|Distância entre dois portos
Orthodromie (ligne la plus courte sur la sphère), pas un itinéraire maritime : contournements, caps et zones interdites ne sont pas comptés.|Great-circle distance (the shortest line on the globe), not a sailing route: detours, headlands and restricted areas are not taken into account.|Großkreisentfernung (kürzeste Linie auf der Kugel), keine Seeroute: Umwege, Landspitzen und Sperrgebiete sind nicht berücksichtigt.|Ortodromia (la linea più breve sulla sfera), non una rotta marittima: aggiramenti, capi e zone vietate non sono conteggiati.|Ortodrómica (la línea más corta sobre la esfera), no es una ruta marítima: no se cuentan rodeos, cabos ni zonas prohibidas.|Ortodrómia (a linha mais curta sobre a esfera), não é uma rota marítima: desvios, cabos e zonas interditas não são contabilizados.
Port de départ|Departure port|Abfahrtshafen|Porto di partenza|Puerto de salida|Porto de partida
Port d'arrivée|Arrival port|Zielhafen|Porto di arrivo|Puerto de llegada|Porto de chegada
Données © les contributeurs d'|Data © contributors to|Daten © Mitwirkende von|Dati © i contributori di|Datos © los colaboradores de|Dados © os colaboradores do
, licence ODbL, et|, ODbL licence, and|, ODbL-Lizenz, und|, licenza ODbL, e|, licencia ODbL, y|, licença ODbL, e
, licence CC-BY 4.0. Relevé du 2026-11-27. Les informations de navigation sont indicatives : vérifiez-les auprès de la capitainerie et des documents nautiques officiels.|, CC-BY 4.0 licence. Surveyed on 2026-11-27. Navigation information is indicative only: check it with the harbour office and official nautical publications.|, CC-BY-4.0-Lizenz. Stand 2026-11-27. Die nautischen Angaben sind unverbindlich: Prüfen Sie sie beim Hafenmeister und in den amtlichen nautischen Unterlagen.|, licenza CC-BY 4.0. Rilevamento del 2026-11-27. Le informazioni per la navigazione sono indicative: verificale presso la capitaneria e sui documenti nautici ufficiali.|, licencia CC-BY 4.0. Datos del 2026-11-27. La información náutica es orientativa: compruébela en la capitanía y en las publicaciones náuticas oficiales.|, licença CC-BY 4.0. Levantamento de 2026-11-27. As informações de navegação são indicativas: confirme-as junto da capitania e nos documentos náuticos oficiais.
aucun port avec ce filtre|no port matches this filter|kein Hafen mit diesem Filter|nessun porto con questo filtro|ningún puerto con este filtro|nenhum porto com este filtro
les fonds de la mer, et les noms|the seabed|der Meeresboden|i fondali marini|los fondos marinos|os fundos marinhos
Port sans nom|Unnamed port|Hafen ohne Namen|Porto senza nome|Puerto sin nombre|Porto sem nome
Site du port|Port website|Website des Hafens|Sito del porto|Web del puerto|Site do porto
Voir sur la carte|Show on map|Auf der Karte zeigen|Mostra sulla mappa|Ver en el mapa|Ver no mapa
Ouvrir la fiche de|Open the guide for|Seite öffnen:|Apri la scheda di|Abrir la ficha de|Abrir a ficha de
port affiché|port shown|Hafen angezeigt|porto mostrato|puerto mostrado|porto apresentado
ports affichés|ports shown|Häfen angezeigt|porti mostrati|puertos mostrados|portos apresentados
sur|of|von|su|de|de
ports|ports|Häfen|porti|puertos|portos
places|berths|Liegeplätze|posti|amarres|lugares
VHF canal|VHF channel|UKW-Kanal|VHF canale|VHF canal|VHF canal
km, soit|km, i.e.|km, also|km, pari a|km, es decir,|km, ou seja,
milles nautiques (vol d'oiseau)|nautical miles (straight line)|Seemeilen (Luftlinie)|miglia nautiche (in linea d'aria)|millas náuticas (en línea recta)|milhas náuticas (em linha reta)
Rien encore pour|Nothing yet for|Noch nichts für|Ancora niente per|Aún no hay nada para|Ainda nada para
: la base couvre|: the database covers|: Die Datenbank umfasst|: la base copre|: la base cubre|: a base abrange
pays.|countries.|Länder.|paesi.|países.|países.
Position indisponible|Position unavailable|Position nicht verfügbar|Posizione non disponibile|Posición no disponible|Posição indisponível
Près de|Near|In der Nähe von|Vicino a|Cerca de|Perto de
· tri par distance|· sorted by distance|· nach Entfernung sortiert|· ordinati per distanza|· ordenados por distancia|· ordenados por distância
Position approximative · tri par distance|Approximate position · sorted by distance|Ungefähre Position · nach Entfernung sortiert|Posizione approssimativa · ordinati per distanza|Posición aproximada · ordenados por distancia|Posição aproximada · ordenados por distância
Recherche…|Searching…|Suche …|Ricerca…|Buscando…|A procurar…
Tri du plus proche au plus lointain|Sorted from nearest to farthest|Von nah nach fern sortiert|Ordinati dal più vicino al più lontano|Ordenados del más cercano al más lejano|Ordenados do mais próximo ao mais distante
Où se mettre à l'abri ? Plan B d'escale — Sailing More|Where to take shelter? Plan B port of refuge — Sailing More|Wo Schutz suchen? Plan B Ausweichhafen — Sailing More|Dove ripararsi? Piano B per lo scalo — Sailing More|¿Dónde resguardarse? Plan B de escala — Sailing More|Onde abrigar-se? Plano B de escala — Sailing More
Où se mettre à l'abri ?|Where to take shelter?|Wo Schutz suchen?|Dove ripararsi?|¿Dónde resguardarse?|Onde abrigar-se?
Les fiches →|Port guides →|Hafenseiten →|Le schede →|Las fichas →|As fichas →
Dites d'où vous partez. On vous donne les ports atteignables, du plus proche au plus loin, avec le cap, l'heure d'arrivée et ce qu'il y a autour.|Tell us where you are starting from. We list the ports within reach, nearest first, with the bearing, the arrival time and what is around them.|Sagen Sie, von wo Sie starten. Wir zeigen die erreichbaren Häfen, die nächsten zuerst, mit Kurs, Ankunftszeit und der Umgebung.|Indica da dove parti. Ti diamo i porti raggiungibili, dal più vicino al più lontano, con rotta, ora di arrivo e ciò che c'è nei dintorni.|Diga desde dónde sale. Le damos los puertos alcanzables, del más cercano al más lejano, con el rumbo, la hora de llegada y lo que hay alrededor.|Diga de onde parte. Indicamos os portos ao alcance, do mais próximo ao mais distante, com o rumo, a hora de chegada e o que há em redor.
Dites d'où vous partez : les ports atteignables, classés par distance, avec cap, heure d'arrivée et ce qu'il y a autour (carburant, eau, cale, courses).|Tell us where you start: the ports within reach, sorted by distance, with bearing, arrival time and what is around (fuel, water, slipway, groceries).|Sagen Sie, von wo Sie starten: erreichbare Häfen nach Entfernung, mit Kurs, Ankunftszeit und Umgebung (Treibstoff, Wasser, Slipanlage, Einkauf).|Indica da dove parti: i porti raggiungibili, ordinati per distanza, con rotta, ora di arrivo e dintorni (carburante, acqua, scivolo, spesa).|Diga desde dónde sale: los puertos alcanzables, ordenados por distancia, con rumbo, hora de llegada y lo que hay alrededor (combustible, agua, rampa, compras).|Diga de onde parte: os portos ao alcance, ordenados por distância, com rumo, hora de chegada e o que há em redor (combustível, água, rampa, compras).
Votre position, ou le port d'où vous partez|Your position, or the port you start from|Ihre Position oder Ihr Abfahrtshafen|La tua posizione, o il porto da cui parti|Su posición, o el puerto del que sale|A sua posição, ou o porto de partida
ex. Split, Brest, Meillerie…|e.g. Split, Brest, Meillerie…|z. B. Split, Brest, Meillerie …|es. Split, Brest, Meillerie…|p. ej. Split, Brest, Meillerie…|ex. Split, Brest, Meillerie…
Chercher|Search|Suchen|Cerca|Buscar|Procurar
Autour de moi (position)|Around me (position)|In meiner Nähe (Position)|Intorno a me (posizione)|Cerca de mí (posición)|Perto de mim (posição)
Rayon de recherche|Search radius|Suchradius|Raggio di ricerca|Radio de búsqueda|Raio de pesquisa
Mon bateau (facultatif)|My boat (optional)|Mein Boot (optional)|La mia barca (facoltativo)|Mi barco (opcional)|O meu barco (opcional)
Tirant d'eau (m)|Draught (m)|Tiefgang (m)|Pescaggio (m)|Calado (m)|Calado (m)
Vitesse (nœuds)|Speed (knots)|Geschwindigkeit (Knoten)|Velocità (nodi)|Velocidad (nudos)|Velocidade (nós)
Ou essayer :|Or try:|Oder probieren Sie:|Oppure prova:|O pruebe:|Ou experimente:
le Léman|Lake Geneva|Genfersee|il Lago di Ginevra|el lago Lemán|o lago Lemano
Marseille|Marseille|Marseille|Marsiglia|Marsella|Marselha
Split|Split|Split|Spalato|Split|Split
Brest|Brest|Brest|Brest|Brest|Brest
Les ports autour de votre position|The ports around your position|Die Häfen rund um Ihre Position|I porti intorno alla tua posizione|Los puertos alrededor de su posición|Os portos em redor da sua posição
Distances orthodromiques, caps vrais : les caps, les hauts-fonds et les zones interdites ne sont pas comptés. Ce plan ne remplace ni une carte marine ni le port le plus proche quand la météo se lève. Les services indiqués sont ceux relevés autour du port, pas leur disponibilité.|Great-circle distances, true bearings: headlands, shallows and restricted areas are not taken into account. This tool replaces neither a nautical chart nor the nearest port when the weather turns. The services shown are those recorded around the port, not their availability.|Großkreisentfernungen, rechtweisende Kurse: Landspitzen, Untiefen und Sperrgebiete sind nicht berücksichtigt. Dieser Plan ersetzt weder eine Seekarte noch den nächsten Hafen, wenn das Wetter aufzieht. Die genannten Dienste sind rund um den Hafen erfasst; ihre Verfügbarkeit ist nicht gesichert.|Distanze ortodromiche, rotte vere: capi, bassi fondali e zone vietate non sono conteggiati. Questo piano non sostituisce né una carta nautica né il porto più vicino quando il tempo peggiora. I servizi indicati sono quelli rilevati intorno al porto, non la loro disponibilità.|Distancias ortodrómicas, rumbos verdaderos: no se cuentan cabos, bajos ni zonas prohibidas. Este plan no sustituye ni a una carta náutica ni al puerto más cercano cuando empeora el tiempo. Los servicios indicados son los registrados alrededor del puerto, no su disponibilidad.|Distâncias ortodrómicas, rumos verdadeiros: cabos, baixios e zonas interditas não são contabilizados. Este plano não substitui uma carta náutica nem o porto mais próximo quando o tempo piora. Os serviços indicados são os registados em redor do porto, não a sua disponibilidade.
Toutes les fiches de ports|All port guides|Alle Hafenseiten|Tutte le schede dei porti|Todas las fichas de puertos|Todas as fichas de portos
La carte|The map|Die Karte|La mappa|El mapa|O mapa
Dites d’où vous partez : un nom de port, ou « autour de moi ».|Tell us where you start: a port name, or “around me”.|Sagen Sie, von wo Sie starten: ein Hafenname oder „in meiner Nähe“.|Indica da dove parti: il nome di un porto, o «intorno a me».|Diga desde dónde sale: el nombre de un puerto, o «cerca de mí».|Diga de onde parte: o nome de um porto, ou «perto de mim».
port|port|Hafen|porto|puerto|porto
dans|within|im Umkreis von|entro|en un radio de|num raio de
· tirant|· draught|· Tiefgang|· pescaggio|· calado|· calado
Aucun port dans ce rayon. Élargissez.|No port within this radius. Widen it.|Kein Hafen in diesem Radius. Vergrößern Sie ihn.|Nessun porto in questo raggio. Allargalo.|Ningún puerto en este radio. Amplíelo.|Nenhum porto neste raio. Alargue-o.
cap|bearing|Kurs|rotta|rumbo|rumo
· arrivée vers|· arrival around|· Ankunft gegen|· arrivo verso|· llegada hacia|· chegada por volta das
· près de|· near|· bei|· vicino a|· cerca de|· perto de
Port inconnu. Choisissez-le dans la liste, ou utilisez « Autour de moi ».|Unknown port. Pick it from the list, or use “Around me”.|Unbekannter Hafen. Wählen Sie ihn aus der Liste oder nutzen Sie „In meiner Nähe“.|Porto sconosciuto. Sceglilo dall'elenco o usa «Intorno a me».|Puerto desconocido. Elíjalo en la lista o use «Cerca de mí».|Porto desconhecido. Escolha-o na lista ou use «Perto de mim».
Votre navigateur ne donne pas la position : tapez un nom de port.|Your browser does not provide a position: type a port name.|Ihr Browser liefert keine Position: Geben Sie einen Hafennamen ein.|Il tuo browser non fornisce la posizione: scrivi il nome di un porto.|Su navegador no proporciona la posición: escriba el nombre de un puerto.|O seu navegador não fornece a posição: escreva o nome de um porto.
Recherche de votre position…|Looking for your position…|Ihre Position wird gesucht …|Ricerca della tua posizione…|Buscando su posición…|A procurar a sua posição…
Position refusée : tapez un nom de port.|Position denied: type a port name.|Standort verweigert: Geben Sie einen Hafennamen ein.|Posizione negata: scrivi il nome di un porto.|Posición denegada: escriba el nombre de un puerto.|Posição recusada: escreva o nome de um porto.
Les ports n'ont pas pu être chargés.|The ports could not be loaded.|Die Häfen konnten nicht geladen werden.|Impossibile caricare i porti.|No se han podido cargar los puertos.|Não foi possível carregar os portos.
nord|north|N|nord|norte|norte
nord-est|north-east|NO|nord-est|noreste|nordeste
est|east|O|est|este|este
sud-est|south-east|SO|sud-est|sureste|sudeste
sud|south|S|sud|sur|sul
sud-ouest|south-west|SW|sud-ovest|suroeste|sudoeste
ouest|west|W|ovest|oeste|oeste
nord-ouest|north-west|NW|nord-ovest|noroeste|noroeste
← Sailing More|← Sailing More|← Sailing More|← Sailing More|← Sailing More|← Sailing More
La story|The story|Die Story|La story|La story|A story
Retour à l'accueil|Back to the home page|Zurück zur Startseite|Torna alla home|Volver al inicio|Voltar ao início
La première dit ce qui a changé depuis la veille, la dernière ce qu'on suit demain.|The first says what has changed since the day before, the last what we will follow tomorrow.|x|x|x|x
""")

# Directions « à … d'un point » : clé = forme française de ports_fiches.CARDINAUX_LIEU.
# La barre et le pied D5 (tâche 85).
FIXES.update(_t("""
Sailing More, retour à l’accueil|Sailing More, back to the home page|Sailing More, zurück zur Startseite|Sailing More, torna alla pagina iniziale|Sailing More, volver al inicio|Sailing More, voltar ao início
Toutes les pages du site|All pages of the site|Alle Seiten der Website|Tutte le pagine del sito|Todas las páginas del sitio|Todas as páginas do site
Stages de voile|Sailing courses|Segelkurse|Corsi di vela|Cursos de vela|Cursos de vela
Team building à la voile|Sailing team building|Teambuilding unter Segeln|Team building in barca a vela|Team building a vela|Team building à vela
Comparatif team building|Team building comparison|Teambuilding im Vergleich|Confronto team building|Comparativa de team building|Comparação de team building
Calendrier des régates|Regatta calendar|Regattakalender|Calendario delle regate|Calendario de regatas|Calendário de regatas
Cours théoriques|Theory lessons|Theoriekurse|Lezioni di teoria|Clases teóricas|Aulas teóricas
Références|References|Nachschlagewerke|Riferimenti|Referencias|Referências
Permis en Europe|Boating licences in Europe|Bootsführerscheine in Europa|Patenti nautiche in Europa|Titulaciones náuticas en Europa|Cartas náuticas na Europa
Bourse aux équipiers|Crew finder|Crewbörse|Cerca equipaggio|Bolsa de tripulantes|Bolsa de tripulantes
Bateaux|Boats|Boote|Barche|Barcos|Barcos
Lexique|Glossary|Lexikon|Glossario|Léxico|Léxico
Ports du monde|Ports of the world|Häfen der Welt|Porti del mondo|Puertos del mundo|Portos do mundo
Chants de marins|Sea shanties|Seemannslieder|Canti marinareschi|Canciones marineras|Cantigas de marinheiros
Annonceurs|Advertisers|Werbepartner|Inserzionisti|Anunciantes|Anunciantes
Qui sommes-nous ?|About us|Über uns|Chi siamo|Quiénes somos|Quem somos
Stages · Courses|Courses|Segelkurse|Corsi|Cursos|Cursos
Régates · Regattas|Regattas|Regatten|Regate|Regatas|Regatas
Cours · Lessons|Lessons|Unterricht|Lezioni|Clases|Aulas
Règles · Rules|Rules|Regeln|Regole|Reglas|Regras
Lexique · Glossary|Glossary|Lexikon|Glossario|Léxico|Léxico
Mentions légales · Legal notice|Legal notice|Impressum|Note legali|Aviso legal|Aviso legal
Confidentialité · Privacy|Privacy|Datenschutz|Privacy|Privacidad|Privacidade
Suppression de données · Data deletion|Data deletion|Datenlöschung|Cancellazione dei dati|Eliminación de datos|Eliminação de dados
"""))

DIRECTIONS = _t("""
au nord|north|nördlich|a nord|al norte|a norte
au nord-est|north-east|nordöstlich|a nord-est|al noreste|a nordeste
à l'est|east|östlich|a est|al este|a este
au sud-est|south-east|südöstlich|a sud-est|al sureste|a sudeste
au sud|south|südlich|a sud|al sur|a sul
au sud-ouest|south-west|südwestlich|a sud-ovest|al suroeste|a sudoeste
à l'ouest|west|westlich|a ovest|al oeste|a oeste
au nord-ouest|north-west|nordwestlich|a nord-ovest|al noroeste|a noroeste
""")

PAYS = _t("""
Afrique du Sud|South Africa|Südafrika|Sudafrica|Sudáfrica|África do Sul
Albanie|Albania|Albanien|Albania|Albania|Albânia
Algérie|Algeria|Algerien|Algeria|Argelia|Argélia
Allemagne|Germany|Deutschland|Germania|Alemania|Alemanha
Arabie saoudite|Saudi Arabia|Saudi-Arabien|Arabia Saudita|Arabia Saudí|Arábia Saudita
Argentine|Argentina|Argentinien|Argentina|Argentina|Argentina
Austria|Austria|Österreich|Austria|Austria|Áustria
Bahamas|Bahamas|Bahamas|Bahamas|Bahamas|Baamas
Barbade|Barbados|Barbados|Barbados|Barbados|Barbados
Belgique|Belgium|Belgien|Belgio|Bélgica|Bélgica
Bermudes|Bermuda|Bermuda|Bermuda|Bermudas|Bermudas
Bolivie|Bolivia|Bolivien|Bolivia|Bolivia|Bolívia
Brésil|Brazil|Brasilien|Brasile|Brasil|Brasil
Bulgarie|Bulgaria|Bulgarien|Bulgaria|Bulgaria|Bulgária
Canada|Canada|Kanada|Canada|Canadá|Canadá
Chili|Chile|Chile|Cile|Chile|Chile
Chypre|Cyprus|Zypern|Cipro|Chipre|Chipre
Colombie|Colombia|Kolumbien|Colombia|Colombia|Colômbia
Costa Rica|Costa Rica|Costa Rica|Costa Rica|Costa Rica|Costa Rica
Croatie|Croatia|Kroatien|Croazia|Croacia|Croácia
Cuba|Cuba|Kuba|Cuba|Cuba|Cuba
Czech republic|Czech Republic|Tschechien|Repubblica Ceca|República Checa|Chéquia
Côte d'Ivoire|Ivory Coast|Elfenbeinküste|Costa d'Avorio|Costa de Marfil|Costa do Marfim
Danemark|Denmark|Dänemark|Danimarca|Dinamarca|Dinamarca
Espagne|Spain|Spanien|Spagna|España|Espanha
Estonie|Estonia|Estland|Estonia|Estonia|Estónia
Faroe islands|Faroe Islands|Färöer|Isole Fær Øer|Islas Feroe|Ilhas Faroé
Finlande|Finland|Finnland|Finlandia|Finlandia|Finlândia
France|France|Frankreich|Francia|Francia|França
Georgia|Georgia|Georgien|Georgia|Georgia|Geórgia
Ghana|Ghana|Ghana|Ghana|Ghana|Gana
Grèce|Greece|Griechenland|Grecia|Grecia|Grécia
Guadeloupe|Guadeloupe|Guadeloupe|Guadalupa|Guadalupe|Guadalupe
Guatemala|Guatemala|Guatemala|Guatemala|Guatemala|Guatemala
Guernsey|Guernsey|Guernsey|Guernsey|Guernsey|Guernsey
Guernsey and jersey|Guernsey and Jersey|Guernsey und Jersey|Guernsey e Jersey|Guernsey y Jersey|Guernsey e Jersey
Haïti|Haiti|Haiti|Haiti|Haití|Haiti
Honduras|Honduras|Honduras|Honduras|Honduras|Honduras
Hungary|Hungary|Ungarn|Ungheria|Hungría|Hungria
Irlande|Ireland|Irland|Irlanda|Irlanda|Irlanda
Islande|Iceland|Island|Islanda|Islandia|Islândia
Isle of man|Isle of Man|Isle of Man|Isola di Man|Isla de Man|Ilha de Man
Israël|Israel|Israel|Israele|Israel|Israel
Italie|Italy|Italien|Italia|Italia|Itália
Jamaïque|Jamaica|Jamaika|Giamaica|Jamaica|Jamaica
Jersey|Jersey|Jersey|Jersey|Jersey|Jersey
Kenya|Kenya|Kenia|Kenya|Kenia|Quénia
Lettonie|Latvia|Lettland|Lettonia|Letonia|Letónia
Lituanie|Lithuania|Litauen|Lituania|Lituania|Lituânia
Luxembourg|Luxembourg|Luxemburg|Lussemburgo|Luxemburgo|Luxemburgo
Madagascar|Madagascar|Madagaskar|Madagascar|Madagascar|Madagáscar
Malte|Malta|Malta|Malta|Malta|Malta
Maroc|Morocco|Marokko|Marocco|Marruecos|Marrocos
Martinique|Martinique|Martinique|Martinica|Martinica|Martinica
Mexique|Mexico|Mexiko|Messico|México|México
Monaco|Monaco|Monaco|Monaco|Mónaco|Mónaco
Monténégro|Montenegro|Montenegro|Montenegro|Montenegro|Montenegro
Mozambique|Mozambique|Mosambik|Mozambico|Mozambique|Moçambique
Nicaragua|Nicaragua|Nicaragua|Nicaragua|Nicaragua|Nicarágua
Nigéria|Nigeria|Nigeria|Nigeria|Nigeria|Nigéria
Norvège|Norway|Norwegen|Norvegia|Noruega|Noruega
Panama|Panama|Panama|Panama|Panamá|Panamá
Paraguay|Paraguay|Paraguay|Paraguay|Paraguay|Paraguai
Pays-Bas|Netherlands|Niederlande|Paesi Bassi|Países Bajos|Países Baixos
Pologne|Poland|Polen|Polonia|Polonia|Polónia
Porto Rico|Puerto Rico|Puerto Rico|Porto Rico|Puerto Rico|Porto Rico
Portugal|Portugal|Portugal|Portogallo|Portugal|Portugal
Pérou|Peru|Peru|Perù|Perú|Peru
Roumanie|Romania|Rumänien|Romania|Rumanía|Roménia
Royaume-Uni|United Kingdom|Vereinigtes Königreich|Regno Unito|Reino Unido|Reino Unido
République dominicaine|Dominican Republic|Dominikanische Republik|Repubblica Dominicana|República Dominicana|República Dominicana
Salvador|El Salvador|El Salvador|El Salvador|El Salvador|Salvador
Slovakia|Slovakia|Slowakei|Slovacchia|Eslovaquia|Eslováquia
Slovénie|Slovenia|Slowenien|Slovenia|Eslovenia|Eslovénia
St barthelemy|Saint Barthélemy|Saint-Barthélemy|Saint-Barthélemy|San Bartolomé|São Bartolomeu
Suède|Sweden|Schweden|Svezia|Suecia|Suécia
Sénégal|Senegal|Senegal|Senegal|Senegal|Senegal
Tanzanie|Tanzania|Tansania|Tanzania|Tanzania|Tanzânia
Trinité-et-Tobago|Trinidad and Tobago|Trinidad und Tobago|Trinidad e Tobago|Trinidad y Tobago|Trindade e Tobago
Tunisie|Tunisia|Tunesien|Tunisia|Túnez|Tunísia
Turquie|Turkey|Türkei|Turchia|Turquía|Turquia
Ukraine|Ukraine|Ukraine|Ucraina|Ucrania|Ucrânia
Uruguay|Uruguay|Uruguay|Uruguay|Uruguay|Uruguai
Venezuela|Venezuela|Venezuela|Venezuela|Venezuela|Venezuela
pays non précisé|country not specified|Land nicht angegeben|paese non indicato|país no indicado|país não indicado
Pays non précisé|Country not specified|Land nicht angegeben|Paese non indicato|País no indicado|País não indicado
Égypte|Egypt|Ägypten|Egitto|Egipto|Egito
Équateur|Ecuador|Ecuador|Ecuador|Ecuador|Equador
États-Unis|United States|Vereinigte Staaten|Stati Uniti|Estados Unidos|Estados Unidos
""")

# La dernière entrée de FIXES portait des « x » : la phrase des stories est écrite ici en entier.
FIXES["La première dit ce qui a changé depuis la veille, la dernière ce qu'on suit demain."] = [
    "The first says what has changed since the day before, the last what we will follow tomorrow.",
    "Die erste zeigt, was sich seit dem Vortag geändert hat, die letzte, was wir morgen verfolgen.",
    "La prima dice cosa è cambiato rispetto al giorno prima, l'ultima cosa seguiremo domani.",
    "La primera cuenta qué ha cambiado desde la víspera; la última, qué seguiremos mañana.",
    "A primeira diz o que mudou desde a véspera; a última, o que vamos acompanhar amanhã."]
# Abréviations allemandes des points cardinaux (rose des vents de escale.html), écrites en toutes lettres.
for _k, _v in {"nord": "Nord", "nord-est": "Nordost", "est": "Ost", "sud-est": "Südost", "sud": "Süd",
               "sud-ouest": "Südwest", "ouest": "West", "nord-ouest": "Nordwest"}.items():
    FIXES[_k][1] = _v

MOIS = {
    "en": "January February March April May June July August September October November December".split(),
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split(),
    "it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(),
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
    "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(),
}
MOIS_FR = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
JOURS_FR = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
JOURS = {
    "en": "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(),
    "de": "Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag".split(),
    "it": "lunedì martedì mercoledì giovedì venerdì sabato domenica".split(),
    "es": "lunes martes miércoles jueves viernes sábado domingo".split(),
    "pt": "segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo".split(),
}
# {j} jour de la semaine, {n} quantième, {m} mois, {a} année
DATE = {"en": "{n} {m} {a}", "de": "{n}. {m} {a}", "it": "{n} {m} {a}", "es": "{n} de {m} de {a}", "pt": "{n} de {m} de {a}"}


def _r(motif, *sorties):
    assert len(sorties) == 5, motif
    return [motif, list(sorties)]


_DIST = r"[\d.,]+ (?:m|km)"
_DIR = "(?:" + "|".join(DIRECTIONS) + ")"

# Motifs : mêmes expressions en Python et en JavaScript (pas de groupe nommé, pas de drapeau).
# {1} repris tel quel · {t1} traduit (sinon le motif échoue) · {d1} décimale (virgule → point en anglais)
# {D1} date française « 27 novembre 2026 » · {J1} jour de la semaine.
MOTIFS = [
    _r(r"^Les (\d+) chants$", "The {1} songs", "Die {1} Lieder", "I {1} canti", "Las {1} canciones", "As {1} cantigas"),
    _r(rf"^({_DIST}) ({_DIR})$", "{d1} {t2}", "{d1} {t2}", "{d1} {t2}", "{d1} {t2}", "{d1} {t2}"),
    _r(rf"^— ({_DIST} {_DIR})$", "— {t1}", "— {t1}", "— {t1}", "— {t1}", "— {t1}"),
    _r(rf"^(.+) — ({_DIST} {_DIR})$", "{1} — {t2}", "{1} — {t2}", "{1} — {t2}", "{1} — {t2}", "{1} — {t2}"),
    _r(rf"^(carburant|eau|cale|accastillage|courses|plage|eau potable) ({_DIST})$",
       "{t1} {d2}", "{t1} {d2}", "{t1} {d2}", "{t1} {d2}", "{t1} {d2}"),
    _r(r"^([\d.]+)° ([NS]), ([\d.]+)° E$", "{1}° {2}, {3}° E", "{1}° {2}, {3}° O", "{1}° {2}, {3}° E", "{1}° {2}, {3}° E", "{1}° {2}, {3}° E"),
    _r(r"^([\d.]+)° ([NS]), ([\d.]+)° O$", "{1}° {2}, {3}° W", "{1}° {2}, {3}° W", "{1}° {2}, {3}° O", "{1}° {2}, {3}° O", "{1}° {2}, {3}° O"),
    _r(r"^Latitude (-?[\d.]+)$", "Latitude {1}", "Breite {1}", "Latitudine {1}", "Latitud {1}", "Latitude {1}"),
    _r(r"^Longitude (-?[\d.]+)$", "Longitude {1}", "Länge {1}", "Longitudine {1}", "Longitud {1}", "Longitude {1}"),
    _r(r"^Carte du port : (.+)$", "Port map: {1}", "Hafenkarte: {1}", "Mappa del porto: {1}", "Mapa del puerto: {1}", "Mapa do porto: {1}"),
    _r(r"^Autres ports — (.+)$", "Other ports — {t1}", "Weitere Häfen — {t1}", "Altri porti — {t1}", "Otros puertos — {t1}", "Outros portos — {t1}"),
    _r(r"^(\d+) fiches de ports (?:en|au|aux|à) (.+)$", "{t2}: {1} port guides", "{t2}: {1} Hafenseiten",
       "{t2}: {1} schede di porti", "{t2}: {1} fichas de puertos", "{t2}: {1} fichas de portos"),
    _r(r"^(\d+) fiches de ports$", "{1} port guides", "{1} Hafenseiten", "{1} schede di porti", "{1} fichas de puertos", "{1} fichas de portos"),
    _r(r"^Sources : OpenStreetMap et EMODnet, relevé du (\d+ \S+ \d{4})\. Les informations portent sur la présence d'un équipement, pas sur sa disponibilité : appelez le port avant d'y compter\.( Une erreur \?)?$",
       "Sources: OpenStreetMap and EMODnet, data of {D1}. The information concerns the presence of a facility, not its availability: call the port before relying on it.{?2 Found a mistake?}",
       "Quellen: OpenStreetMap und EMODnet, Stand {D1}. Die Angaben betreffen das Vorhandensein einer Einrichtung, nicht ihre Verfügbarkeit: Rufen Sie den Hafen an, bevor Sie sich darauf verlassen.{?2 Ein Fehler?}",
       "Fonti: OpenStreetMap ed EMODnet, rilevamento del {D1}. Le informazioni riguardano la presenza di un servizio, non la sua disponibilità: chiama il porto prima di farci affidamento.{?2 Un errore?}",
       "Fuentes: OpenStreetMap y EMODnet, datos del {D1}. La información se refiere a la existencia de un equipamiento, no a su disponibilidad: llame al puerto antes de contar con él.{?2 ¿Un error?}",
       "Fontes: OpenStreetMap e EMODnet, levantamento de {D1}. As informações referem-se à existência de um equipamento, não à sua disponibilidade: telefone para o porto antes de contar com ele.{?2 Um erro?}"),
    _r(r"^(\d+) ports documentés, (\d+) pays\. Chaque fiche donne la position, ce que la source sait du port, ce qu'il y a autour, et les ports les plus proches avec leur distance\.$",
       "{1} documented ports in {2} countries. Each guide gives the position, what the source knows about the port, what is around it, and the nearest ports with their distance.",
       "{1} erfasste Häfen in {2} Ländern. Jede Seite nennt die Position, die bekannten Angaben zum Hafen, die Umgebung und die nächsten Häfen mit Entfernung.",
       "{1} porti documentati, {2} paesi. Ogni scheda indica la posizione, ciò che la fonte sa del porto, cosa c'è intorno e i porti più vicini con la distanza.",
       "{1} puertos documentados, {2} países. Cada ficha indica la posición, lo que la fuente sabe del puerto, lo que hay alrededor y los puertos más cercanos con su distancia.",
       "{1} portos documentados, {2} países. Cada ficha indica a posição, o que a fonte sabe sobre o porto, o que há em redor e os portos mais próximos com a respetiva distância."),
    _r(r"^Chaque port a sa fiche : coordonnées, places, services, contacts et ports les plus proches\. (\d+) ports documentés, par pays\.$",
       "Every port has its guide: coordinates, berths, services, contacts and nearest ports. {1} documented ports, by country.",
       "Jeder Hafen hat seine Seite: Koordinaten, Liegeplätze, Dienste, Kontakte und nächste Häfen. {1} erfasste Häfen nach Ländern.",
       "Ogni porto ha la sua scheda: coordinate, posti barca, servizi, contatti e porti vicini. {1} porti documentati, per paese.",
       "Cada puerto tiene su ficha: coordenadas, amarres, servicios, contactos y puertos cercanos. {1} puertos documentados, por país.",
       "Cada porto tem a sua ficha: coordenadas, lugares, serviços, contactos e portos próximos. {1} portos documentados, por país."),
    _r(r"^Ports et marinas du monde : carte et annuaire \| Sailing More$", "Ports and marinas of the world: map and directory | Sailing More",
       "Häfen und Marinas der Welt: Karte und Verzeichnis | Sailing More", "Porti e marine del mondo: mappa ed elenco | Sailing More",
       "Puertos y marinas del mundo: mapa y directorio | Sailing More", "Portos e marinas do mundo: mapa e diretório | Sailing More"),
    _r(r"^(\d+) ports, marinas et mouillages relevés dans OpenStreetMap et EMODnet \((\d+) pays\)\. Cherchez un port, parcourez un pays, mesurez la distance à vol d'oiseau entre deux ports\.$",
       "{1} ports, marinas and anchorages listed in OpenStreetMap and EMODnet ({2} countries). Search for a port, browse a country, measure the straight-line distance between two ports.",
       "{1} Häfen, Marinas und Ankerplätze aus OpenStreetMap und EMODnet ({2} Länder). Hafen suchen, Land durchstöbern, Luftlinie zwischen zwei Häfen messen.",
       "{1} porti, marine e ancoraggi rilevati in OpenStreetMap ed EMODnet ({2} paesi). Cerca un porto, esplora un paese, misura la distanza in linea d'aria tra due porti.",
       "{1} puertos, marinas y fondeaderos registrados en OpenStreetMap y EMODnet ({2} países). Busque un puerto, recorra un país, mida la distancia en línea recta entre dos puertos.",
       "{1} portos, marinas e fundeadouros registados no OpenStreetMap e no EMODnet ({2} países). Procure um porto, percorra um país, meça a distância em linha reta entre dois portos."),
    _r(r"^(\d+) ports, marinas et mouillages \(OpenStreetMap et EMODnet\) : cherchez par nom ou par pays, voyez la carte et calculez la distance entre deux ports\.$",
       "{1} ports, marinas and anchorages (OpenStreetMap and EMODnet): search by name or country, view the map and work out the distance between two ports.",
       "{1} Häfen, Marinas und Ankerplätze (OpenStreetMap und EMODnet): nach Name oder Land suchen, Karte ansehen und Entfernungen berechnen.",
       "{1} porti, marine e ancoraggi (OpenStreetMap ed EMODnet): cerca per nome o paese, guarda la mappa e calcola la distanza tra due porti.",
       "{1} puertos, marinas y fondeaderos (OpenStreetMap y EMODnet): busque por nombre o país, vea el mapa y calcule la distancia entre dos puertos.",
       "{1} portos, marinas e fundeadouros (OpenStreetMap e EMODnet): procure por nome ou país, veja o mapa e calcule a distância entre dois portos."),
    # --- stories ---
    _r(r"^La story du (\S+) (\d+ \S+ \d{4}) — Sailing More$", "The story of {J1}, {D2} — Sailing More", "Die Story vom {J1}, {D2} — Sailing More",
       "La story di {J1} {D2} — Sailing More", "La story del {J1} {D2} — Sailing More", "A story de {J1}, {D2} — Sailing More"),
    _r(r"^du (\S+) (\d+ \S+ \d{4})$", "of {J1}, {D2}", "vom {J1}, {D2}", "di {J1} {D2}", "del {J1} {D2}", "de {J1}, {D2}"),
    _r(r"^Les (\d+) feuilles de la story du (\S+) (\d+ \S+ \d{4}) : classements, écarts et photos du jour\.$",
       "The {1} story cards of {J2}, {D3}: standings, gaps and photos of the day.",
       "Die {1} Story-Tafeln vom {J2}, {D3}: Ranglisten, Abstände und Fotos des Tages.",
       "Le {1} schede della story di {J2} {D3}: classifiche, distacchi e foto del giorno.",
       "Las {1} láminas de la story del {J2} {D3}: clasificaciones, diferencias y fotos del día.",
       "Os {1} cartões da story de {J2}, {D3}: classificações, diferenças e fotos do dia."),
    _r(r"^(\d+) feuilles, publiées sur Instagram et Facebook le soir même, dans l'ordre de la soirée : la première annonce la date, la dernière regarde devant\.$",
       "{1} cards, published on Instagram and Facebook that same evening, in the order of the evening: the first announces the date, the last looks ahead.",
       "{1} Tafeln, noch am selben Abend auf Instagram und Facebook veröffentlicht, in der Reihenfolge des Abends: Die erste nennt das Datum, die letzte blickt nach vorn.",
       "{1} schede, pubblicate su Instagram e Facebook la sera stessa, nell'ordine della serata: la prima annuncia la data, l'ultima guarda avanti.",
       "{1} láminas, publicadas en Instagram y Facebook esa misma noche, en el orden de la velada: la primera anuncia la fecha, la última mira hacia delante.",
       "{1} cartões, publicados no Instagram e no Facebook nessa mesma noite, pela ordem do serão: o primeiro anuncia a data, o último olha em frente."),
    _r(r"^Les (\d+) feuilles publiées à 18 h sur Instagram et Facebook\. (La première .+)$",
       "The {1} cards published at 6 pm on Instagram and Facebook. {t2}", "Die {1} Tafeln, um 18 Uhr auf Instagram und Facebook veröffentlicht. {t2}",
       "Le {1} schede pubblicate alle 18 su Instagram e Facebook. {t2}", "Las {1} láminas publicadas a las 18 h en Instagram y Facebook. {t2}",
       "Os {1} cartões publicados às 18 h no Instagram e no Facebook. {t2}"),
    _r(r"^La soirée en (\d+) feuilles — la date devant\.$", "The evening in {1} cards — the date first.", "Der Abend in {1} Tafeln — das Datum zuerst.",
       "La serata in {1} schede — la data davanti.", "La velada en {1} láminas — la fecha delante.", "O serão em {1} cartões — a data à frente."),
    _r(r"^(\S+) (\d+) (\S+), en (\d+) feuilles\.$", "{J1}, {2} {M3}, in {4} cards.", "{J1}, {2}. {M3}, in {4} Tafeln.",
       "{J1} {2} {M3}, in {4} schede.", "{J1} {2} de {M3}, en {4} láminas.", "{J1}, {2} de {M3}, em {4} cartões."),
    _r(r"^Les (\d+) premières feuilles du (\S+) (\d+) (\S+) (\d{4}) tenues en éventail$",
       "The first {1} cards of {J2}, {3} {M4} {5}, fanned out", "Die ersten {1} Tafeln vom {J2}, {3}. {M4} {5}, aufgefächert",
       "Le prime {1} schede di {J2} {3} {M4} {5} aperte a ventaglio", "Las {1} primeras láminas del {J2} {3} de {M4} de {5} en abanico",
       "Os primeiros {1} cartões de {J2}, {3} de {M4} de {5}, em leque"),
    _r(r"^La soirée du (.+) en éventail$", "The evening of {D1}, fanned out", "Der Abend vom {D1}, aufgefächert", "La serata del {D1} a ventaglio",
       "La velada del {D1} en abanico", "O serão de {D1} em leque"),
    _r(r"^Feuille (\d+) de la story du ([\d-]+)$", "Card {1} of the story of {2}", "Tafel {1} der Story vom {2}", "Scheda {1} della story del {2}",
       "Lámina {1} de la story del {2}", "Cartão {1} da story de {2}"),
    # --- valeurs OpenStreetMap chiffrées ---
    _r(r"^([\d.,]+) feet$", "{d1} ft", "{1} Fuß", "{1} piedi", "{1} pies", "{1} pés"),
    _r(r"^([\d.,]+) fathoms$", "{d1} fathoms", "{1} Faden", "{1} braccia", "{1} brazas", "{1} braças"),
]

# Chaînes arrivées après la tâche 42 : lien d'évitement (accessibilite_site), zoom de la carte des
# fiches, contenu en HTML réel de ports.html (ports_html_statique) et pagination (tâche 37, 04/12/2026).
FIXES.update(_t("""
Aller au contenu|Skip to content|Zum Inhalt springen|Vai al contenuto|Saltar al contenido|Saltar para o conteúdo
Zoom avant|Zoom in|Vergrößern|Ingrandisci|Acercar|Aproximar
Zoom arrière|Zoom out|Verkleinern|Riduci|Alejar|Afastar
Recentrer la carte|Re-centre the map|Karte neu zentrieren|Ricentra la mappa|Volver a centrar el mapa|Recentrar o mapa
Les ports par pays|Ports by country|Häfen nach Ländern|I porti per paese|Los puertos por país|Os portos por país
l'index des fiches de ports|the index of port guides|Verzeichnis der Hafenseiten|l'indice delle schede dei porti|el índice de fichas de puertos|o índice das fichas de portos
Ports relevés (OpenStreetMap, EMODnet) et fiches par pays|Ports listed (OpenStreetMap, EMODnet) and port guides by country|Erfasste Häfen (OpenStreetMap, EMODnet) und Hafenseiten nach Ländern|Porti rilevati (OpenStreetMap, EMODnet) e schede per paese|Puertos registrados (OpenStreetMap, EMODnet) y fichas por país|Portos registados (OpenStreetMap, EMODnet) e fichas por país
Ports relevés|Ports listed|Erfasste Häfen|Porti rilevati|Puertos registrados|Portos registados
Le reste du site|The rest of the site|Der Rest der Website|Il resto del sito|El resto del sitio|O resto do site
Pages|Pages|Seiten|Pagine|Páginas|Páginas
Pages du site|Site pages|Seiten der Website|Pagine del sito|Páginas del sitio|Páginas do site
"""))

MOTIFS.append(_r(r"^La base compte (\d+) ports, marinas et mouillages nommés dans (\d+) pays\. Le tableau donne, pour chaque pays, le nombre de ports relevés et le nombre de fiches détaillées disponibles ; la liste dessous cite les ports les plus renseignés de chaque pays\. Toutes les fiches sont réunies dans$",
    "The database holds {1} named ports, marinas and anchorages in {2} countries. For each country, the table gives the number of ports listed and the number of detailed guides available; the list below names the best documented ports of each country. All the guides are gathered in",
    "Die Datenbank enthält {1} benannte Häfen, Marinas und Ankerplätze in {2} Ländern. Die Tabelle nennt für jedes Land die Zahl der erfassten Häfen und der verfügbaren ausführlichen Hafenseiten; die Liste darunter führt die am besten dokumentierten Häfen jedes Landes auf. Alle Hafenseiten finden Sie im",
    "La base conta {1} porti, marine e ancoraggi con nome in {2} paesi. Per ogni paese la tabella indica il numero di porti rilevati e di schede dettagliate disponibili; l'elenco sottostante cita i porti più documentati di ogni paese. Tutte le schede sono riunite qui:",
    "La base reúne {1} puertos, marinas y fondeaderos con nombre en {2} países. La tabla indica, para cada país, el número de puertos registrados y de fichas detalladas disponibles; la lista de abajo cita los puertos mejor documentados de cada país. Todas las fichas están reunidas en",
    "A base conta {1} portos, marinas e fundeadouros com nome em {2} países. A tabela indica, para cada país, o número de portos registados e de fichas detalhadas disponíveis; a lista abaixo cita os portos mais documentados de cada país. Todas as fichas estão reunidas em"))
