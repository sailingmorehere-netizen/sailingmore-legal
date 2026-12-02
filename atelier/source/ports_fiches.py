"""Une page par port, à partir de `projets/sailingmore/ports.sqlite` (lecture seule).

Chaque port nommé qui porte au moins une information utile reçoit sa fiche : nom, pays,
coordonnées, type, tout ce que la source donne (place, site, téléphone, eau, carburant…), les ports
les plus proches avec distance et cap, et les liens de navigation. Le contenu propre à la fiche —
position, distances, caps, attributs — est calculé, jamais recopié : deux fiches ne disent pas la
même chose.

Sortie : `projets/sailingmore/site/ports/<pays>/<slug>-<id>.html` + `ports/index.html` +
`ports/fiches.css`. Le manifeste `cache/ports-fiches.json` évite de réécrire une fiche inchangée :
un relevé ajoute des ports, il ne refait pas les 17 000 pages.

    python3 scripts/ports_fiches.py --essai 20     # 20 fiches dans cache/scratch, rien de publié
    python3 scripts/ports_fiches.py                # tout, incrémental
"""
import argparse
import hashlib
import html
import json
import math
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

RACINE = Path("/opt/data")
DB = RACINE / "projets/sailingmore/ports.sqlite"
SITE = RACINE / "projets/sailingmore/site"
SORTIE = SITE / "ports"
MANIFESTE = RACINE / "cache/ports-fiches.json"
# Les notices rédigées, une par port retenu : hors de la base (refaite par les imports OSM) et hors
# du site (le JSON n'a rien à faire en ligne).
DESCRIPTIFS = RACINE / "ports-descriptions.json"
# Photo et webcam par port : correspondance `id -> {photo, webcam}`, hors du HTML (tâche 83).
MEDIAS = RACINE / "projets/sailingmore/ports-medias.json"
WEBCAM_VALIDITE_JOURS = 21   # une webcam non revérifiée depuis plus longtemps ne s'affiche pas
BASE_URL = "https://sailingmore.fr"

# Le lien de signalement ne porte aucune adresse en clair : le HTML ne contient que les deux
# morceaux (data-a, data-b) et ce script les recolle au chargement. Sans JavaScript, le lien
# mène à la page de contact. Règle : aucune adresse mail lisible dans une page publiée.
SCRIPT_COURRIEL = """<script>(function () {
  var liens = document.querySelectorAll('a.courriel[data-a][data-b]');
  for (var i = 0; i < liens.length; i++) {
    var a = liens[i], adresse = a.getAttribute('data-a') + '@' + a.getAttribute('data-b');
    var sujet = a.getAttribute('data-sujet');
    a.href = 'mailto:' + adresse + (sujet ? '?subject=' + encodeURIComponent(sujet) : '');
    a.title = adresse;
  }
})();</script>"""


# --- Fonds de carte ---------------------------------------------------------
# Une seule variable décide du moteur d'affichage : `GOOGLE_MAPS_KEY` dans `.env`.
# Clé absente, la carte reste OpenStreetMap, qui ne coûte rien et n'exige aucun compte.
# Une page ne charge jamais les deux moteurs : le HTML publié est celui du moteur retenu.
def cle_google():
    # SANS_GOOGLE=1 force le fond OpenStreetMap, même quand la clé est posée : c'est le retour
    # en arrière quand la clé est cassée ou restreinte de travers, sans toucher au .env.
    if os.environ.get("SANS_GOOGLE"):
        return ""
    k = os.environ.get("GOOGLE_MAPS_KEY", "").strip()
    if k:
        return k
    try:
        for ligne in (RACINE / ".env").read_text().splitlines():
            if ligne.startswith("GOOGLE_MAPS_KEY="):
                return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


CLE_GOOGLE = cle_google()

_CAT_JS = ('{"carburant":["#f5a623","carburant"],"eau":["#3fa9f5","eau"],'
           '"cale":["#9b59b6","cale"],"shipchandler":["#f1c40f","accastillage"],'
           '"supermarché":["#2ecc71","courses"],"plage":["#f7c9a0","plage"]}')

# Le même dessin qu'en Leaflet : le port en rouge, les services autour avec leur couleur,
# les ports voisins en gris, le balisage OpenSeaMap à partir du zoom 10.
_CARTE_GOOGLE = """<script>
/* La carte de la fiche — Google Maps. Port en rouge, services autour colorés,
   ports voisins en gris, balisage OpenSeaMap au zoom. Clé : GOOGLE_MAPS_KEY. */
window.__carteFiche = function () {
  var CAT = @@CAT@@;
  var centre = {lat: @@LAT@@, lng: @@LON@@};
  var carte = new google.maps.Map(document.getElementById('carte'), {
    center: centre, zoom: 13, mapTypeControl: false, streetViewControl: false,
    fullscreenControl: true, scaleControl: true, clickableIcons: false,
    gestureHandling: 'cooperative'
  });
  var info = new google.maps.InfoWindow();
  function point(pos, couleur, rayon, trait, texte) {
    var m = new google.maps.Marker({
      position: pos, map: carte, title: texte || '', zIndex: rayon,
      icon: {path: google.maps.SymbolPath.CIRCLE, scale: rayon, fillColor: couleur,
             fillOpacity: 1, strokeColor: trait, strokeWeight: rayon >= 7 ? 2 : 1.5}
    });
    if (texte) {
      m.addListener('click', function () { info.setContent(texte); info.open(carte, m); });
    }
    return m;
  }
  @@POIS@@.forEach(function (s) {
    var c2 = CAT[s[2]] || ['#9db2c6', s[2]];
    point({lat: s[0], lng: s[1]}, c2[0], 6, '#0a1a2b', s[3] + ' · ' + c2[1] + ' · ' + s[4] + ' km');
  });
  @@PROCHES@@.forEach(function (v) { point({lat: v[0], lng: v[1]}, '#9db2c6', 4, '#0a1a2b', v[2]); });
  point(centre, '#e23a3e', 8, '#ffffff', @@NOM@@);
  var balisage = new google.maps.ImageMapType({
    getTileUrl: function (c) {
      return 'https://tiles.openseamap.org/seamark/' + c.z + '/' + c.x + '/' + c.y + '.png';
    },
    tileSize: new google.maps.Size(256, 256), name: 'Balisage', opacity: 0.9
  });
  function majBalisage() {
    var sur = carte.overlayMapTypes.getLength() > 0;
    if (carte.getZoom() >= 10 && !sur) { carte.overlayMapTypes.push(balisage); }
    else if (carte.getZoom() < 10 && sur) { carte.overlayMapTypes.clear(); }
  }
  google.maps.event.addListenerOnce(carte, 'idle', majBalisage);
  google.maps.event.addListener(carte, 'zoom_changed', majBalisage);
};
</script>
<script async src="https://maps.googleapis.com/maps/api/js?key=@@CLE@@&amp;v=weekly&amp;language=fr&amp;region=FR&amp;callback=__carteFiche"></script>"""

_CARTE_LEAFLET = """<script>
/* La carte de la fiche : le port, les plus proches autour, et le balisage quand on zoome.
   Tuiles OpenStreetMap et OpenSeaMap : aucun compte, aucune clé d'API. */
(function(){
  var c=L.map('carte',{zoomControl:true,scrollWheelZoom:false}).setView([@@LAT@@,@@LON@@],13);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
    maxZoom:18,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · Balisage <a href="https://www.openseamap.org">OpenSeaMap</a>'
  }).addTo(c);
  var b=L.tileLayer('https://tiles.openseamap.org/seamark/{z}/{x}/{y}.png',{maxZoom:18,opacity:.9});
  c.on('zoomend',function(){if(c.getZoom()>=10){if(!c.hasLayer(b))b.addTo(c)}else if(c.hasLayer(b))c.removeLayer(b)});
  L.control.scale({imperial:false,position:'bottomleft'}).addTo(c);
  var CAT=@@CAT@@;
  var spots=@@POIS@@;
  spots.forEach(function(s){
    var c2=CAT[s[2]]||['#9db2c6',s[2]];
    L.circleMarker([s[0],s[1]],{radius:6,color:'#0a1a2b',weight:1.5,fillColor:c2[0],fillOpacity:1})
      .addTo(c).bindTooltip(s[3]+' · '+c2[1]+' · '+s[4]+' km',{direction:'top'});
  });
  var voisins=@@PROCHES@@;
  voisins.forEach(function(v){
    L.circleMarker([v[0],v[1]],{radius:4,color:'#0a1a2b',weight:1,fillColor:'#9db2c6',fillOpacity:.9})
      .addTo(c).bindTooltip(v[2],{direction:'top'});
  });
  L.circleMarker([@@LAT@@,@@LON@@],{radius:8,color:'#fff',weight:2,fillColor:'#e23a3e',fillOpacity:1}).addTo(c);
})();
</script>"""

_TETE_LEAFLET = ('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">\n'
                 '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>')


def bloc_carte(p, json_pois, json_proches):
    """Le <head> et le <script> de la carte, dans le moteur retenu. Un seul, jamais les deux."""
    lat, lon = f"{p['lat']:.5f}", f"{p['lon']:.5f}"
    nom = json.dumps(p["nom"], ensure_ascii=False)
    if CLE_GOOGLE:
        script = (_CARTE_GOOGLE.replace("@@CAT@@", _CAT_JS).replace("@@LAT@@", lat)
                  .replace("@@LON@@", lon).replace("@@POIS@@", json_pois)
                  .replace("@@PROCHES@@", json_proches).replace("@@NOM@@", nom)
                  .replace("@@CLE@@", CLE_GOOGLE))
        return "", script
    script = (_CARTE_LEAFLET.replace("@@CAT@@", _CAT_JS).replace("@@LAT@@", lat)
              .replace("@@LON@@", lon).replace("@@POIS@@", json_pois)
              .replace("@@PROCHES@@", json_proches))
    return _TETE_LEAFLET, script

PAYS_FR = {
    "NLD": "Pays-Bas", "USA": "États-Unis", "SWE": "Suède", "DEU": "Allemagne", "FRA": "France",
    "FIN": "Finlande", "GBR": "Royaume-Uni", "ITA": "Italie", "GRC": "Grèce", "HRV": "Croatie",
    "NOR": "Norvège", "POL": "Pologne", "ESP": "Espagne", "PRT": "Portugal", "DNK": "Danemark",
    "BEL": "Belgique", "IRL": "Irlande", "TUR": "Turquie", "CAN": "Canada", "AUS": "Australie",
    "NZL": "Nouvelle-Zélande", "ZAF": "Afrique du Sud", "BRA": "Brésil", "ARG": "Argentine",
    "CHL": "Chili", "MEX": "Mexique", "MAR": "Maroc", "TUN": "Tunisie", "DZA": "Algérie",
    "EGY": "Égypte", "ISR": "Israël", "CYP": "Chypre", "MLT": "Malte", "SVN": "Slovénie",
    "MNE": "Monténégro", "ALB": "Albanie", "EST": "Estonie", "LVA": "Lettonie", "LTU": "Lituanie",
    "ISL": "Islande", "CHN": "Chine", "JPN": "Japon", "KOR": "Corée du Sud", "IND": "Inde",
    "IDN": "Indonésie", "PHL": "Philippines", "THA": "Thaïlande", "MYS": "Malaisie",
    "SGP": "Singapour", "VNM": "Viêt Nam", "ARE": "Émirats arabes unis", "OMN": "Oman",
    "SAU": "Arabie saoudite", "QAT": "Qatar", "KWT": "Koweït", "BHR": "Bahreïn", "PAK": "Pakistan",
    "LKA": "Sri Lanka", "BGD": "Bangladesh", "MMR": "Birmanie", "KHM": "Cambodge",
    "TWN": "Taïwan", "HKG": "Hong Kong", "RUS": "Russie", "UKR": "Ukraine", "ROU": "Roumanie",
    "BGR": "Bulgarie", "TUN ": "Tunisie", "SEN": "Sénégal", "CIV": "Côte d'Ivoire", "GHA": "Ghana",
    "NGA": "Nigéria", "KEN": "Kenya", "TZA": "Tanzanie", "MOZ": "Mozambique", "MDG": "Madagascar",
    "MUS": "Maurice", "SYC": "Seychelles", "CUB": "Cuba", "DOM": "République dominicaine",
    "HTI": "Haïti", "JAM": "Jamaïque", "BHS": "Bahamas", "BRB": "Barbade", "TTO": "Trinité-et-Tobago",
    "PAN": "Panama", "CRI": "Costa Rica", "GTM": "Guatemala", "HND": "Honduras", "NIC": "Nicaragua",
    "SLV": "Salvador", "COL": "Colombie", "VEN": "Venezuela", "ECU": "Équateur", "PER": "Pérou",
    "URY": "Uruguay", "PRY": "Paraguay", "BOL": "Bolivie", "FJI": "Fidji", "PYF": "Polynésie française",
    "NCL": "Nouvelle-Calédonie", "GUM": "Guam", "PRI": "Porto Rico", "BMU": "Bermudes",
}

TYPES = {
    "marina": "port de plaisance", "port": "port", "harbour": "havre", "mouillage": "mouillage",
    "anchorage": "zone de mouillage", "mooring": "corps-mort", "poste": "poste d'amarrage",
    "berth": "place de port", "lieu": "lieu-dit portuaire", "fishing": "port de pêche",
    "yes": "installation portuaire",
}
ARTICLES = {"zone de mouillage": "une", "place de port": "une", "installation portuaire": "une",
            "marina": "un", "port de plaisance": "un"}


# Ce qu'on montre, dans cet ordre : l'information utile au marin. Le reste des tags OSM
# (recensement américain, codes techniques) ne dit rien au lecteur.
# `Type` et `Usage` n'en sont plus : ils redisaient la nature du lieu, déjà portée par la page, et deux
# étiquettes de ce genre suffisaient à faire passer une fiche vide pour documentée (8 017 fiches indexables
# le 27/11 au lieu de 2 481). Une information, c'est un chiffre, un contact, un service, une adresse.
CHAMPS = [
    ("seamark:mooring:category", "Type de mouillage"),
    ("mooring", "Amarrage"),
    ("capacity", "Capacité annoncée"),
    ("berths", "Places"),
    ("maxdraft", "Tirant d'eau maximal"),
    ("depth", "Profondeur"),
    ("vhf", "Canal VHF"),
    ("phone", "Téléphone"),
    ("email", "Courriel"),
    ("website", "Site web"),
    ("operator", "Exploitant"),
    ("opening_hours", "Horaires"),
    ("fee", "Payant"),
    ("access", "Accès"),
    ("power_supply", "Électricité"),
    ("water", "Eau"),
    ("drinking_water", "Eau potable"),
    ("fuel", "Carburant"),
    ("fuel:diesel", "Gazole"),
    ("fuel:petrol", "Essence"),
    ("sanitary_dump_station", "Vidange eaux noires"),
    ("shower", "Douches"),
    ("toilets", "Toilettes"),
    ("laundry", "Laverie"),
    ("internet_access", "Internet"),
    ("slipway", "Cale de mise à l'eau"),
    ("ramp", "Rampe"),
    ("repair", "Réparation"),
    ("crane", "Grue"),
    ("shelter", "Abri"),
    ("surface", "Surface"),
    ("addr:street", "Adresse"),
    ("addr:city", "Commune"),
    ("addr:postcode", "Code postal"),
    ("description", "Description"),
]

# Les informations qui permettent d'appeler ou de rejoindre le port : c'est ce qu'un marin en
# escale cherche, et ce qui distingue une fiche d'un simple point sur une carte.
# Le marché du site : les pays où un lecteur peut réellement aller. Les fiches hors d'Europe restent
# accessibles (utiles à qui cherche un port lointain) mais ne sont pas proposées à l'index.
EUROPE = {
    "FRA", "NLD", "BEL", "LUX", "DEU", "AUT", "CHE", "ITA", "ESP", "PRT", "GRC", "HRV", "SVN",
    "MLT", "CYP", "TUR", "DNK", "SWE", "NOR", "FIN", "ISL", "IRL", "GBR", "POL", "CZE", "SVK",
    "HUN", "ROU", "BGR", "EST", "LVA", "LTU", "SRB", "MNE", "ALB", "UKR", "MCO", "AND", "GGY",
    "JEY", "IMN", "FRO", "SMR",
}

CHAMPS_CONTACT = {"Adresse", "Commune", "Code postal", "Téléphone", "Courriel", "Site web"}

CARDINAUX = ["nord", "nord-est", "est", "sud-est", "sud", "sud-ouest", "ouest", "nord-ouest"]
CARDINAUX_LIEU = ["au nord", "au nord-est", "à l'est", "au sud-est", "au sud", "au sud-ouest",
                  "à l'ouest", "au nord-ouest"]

# « en Belgique », « au Portugal », « aux Pays-Bas », « à Malte » : une page qui écrit « du Belgique »
# se voit tout de suite comme du texte fabriqué.
PAYS_AU = {"Portugal", "Danemark", "Canada", "Brésil", "Japon", "Maroc", "Koweït", "Qatar", "Sénégal",
           "Ghana", "Nigéria", "Kenya", "Pérou", "Panama", "Guatemala", "Honduras", "Salvador",
           "Venezuela", "Paraguay", "Mexique", "Mozambique", "Cambodge", "Royaume-Uni", "Luxembourg",
           "Monténégro", "Belize", "Sri Lanka", "Pakistan", "Bangladesh", "Viêt Nam", "Vanuatu",
           "Oman", "Bahreïn", "Népal", "Bhoutan", "Nicaragua", "Costa Rica", "Togo", "Bénin",
           "Cameroun", "Gabon", "Congo", "Zimbabwe", "Botswana", "Namibie", "Tchad", "Mali",
           "Niger", "Burkina Faso", "Guinée", "Liberia", "Angola", "Éthiopie", "Soudan"}
PAYS_AUX = {"Pays-Bas", "États-Unis", "Émirats arabes unis", "Bahamas", "Seychelles", "Philippines",
            "Fidji", "Bermudes", "Comores", "Maldives", "Salomon", "Antilles"}
PAYS_A = {"Malte", "Chypre", "Cuba", "Madagascar", "Taïwan", "Singapour", "Hong Kong", "Guam",
          "Porto Rico", "Haïti", "Maurice", "Jamaïque", "Trinité-et-Tobago", "Barbade", "Aruba",
          "Bonaire", "Curaçao", "Saint-Martin", "Guadeloupe", "Martinique", "Réunion", "Mayotte"}

NOMS_GENERIQUES = {"marina", "port", "harbour", "harbor", "haven", "jachthaven", "yachthafen",
                   "porto", "puerto", "mouillage", "anchorage", "jetee", "pontoon", "port de plaisance"}

# Translittération des alphabets qui reviennent dans le relevé (russe, ukrainien, grec).
TRANSLIT = {}
for _grec, _latin in zip("αβγδεζηθικλμνξοπρστυφχψωάέήίόύώϊϋ",
                         ["a", "v", "g", "d", "e", "z", "i", "th", "i", "k", "l", "m", "n", "x", "o",
                          "p", "r", "s", "t", "y", "f", "ch", "ps", "o", "a", "e", "i", "i", "o",
                          "y", "o", "i", "i"]):
    TRANSLIT[_grec] = _latin
TRANSLIT.update({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "zh", "з": "z",
    "и": "i", "й": "i", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya", "і": "i", "ї": "i", "є": "e",
    "ґ": "g", "ў": "u", "ђ": "dj", "ј": "j", "љ": "lj", "њ": "nj", "ћ": "c", "џ": "dz",
    "ø": "o", "æ": "ae", "å": "a", "ß": "ss", "đ": "d", "ł": "l", "þ": "th", "ð": "d",
})


VALEURS = {"marina": "port de plaisance", "ferry_terminal": "terminal de ferry",
           "fishing": "pêche", "mooring": "mouillage", "anchorage": "mouillage",
           "harbour": "havre", "berth": "place", "private": "privé", "public": "public",
           "yes": "oui", "no": "non", "seasonal": "saisonnier", "guest": "visiteurs",
           "small_craft": "petite plaisance", "sport": "sport", "dolphin": "corps-mort fixe",
           "pile": "pieu", "chain": "chaîne", "buoy": "bouée", "crane": "grue"}


def traduire(val):
    v = str(val).strip()
    return VALEURS.get(v.lower(), v.replace("_", " "))


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def cap(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def cardinal(deg):
    return CARDINAUX[int((deg + 22.5) // 45) % 8]


def au_cap(deg):
    return CARDINAUX_LIEU[int((deg + 22.5) // 45) % 8]


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
        "octobre", "novembre", "décembre"]


def date_fr(iso):
    try:
        a, m, j = str(iso)[:10].split("-")
        return f"{int(j)} {MOIS[int(m) - 1]} {a}"
    except (ValueError, IndexError):
        return str(iso)


def km_fmt(d):
    if d < 1:
        return f"{d * 1000:.0f} m"
    if d < 10:
        return f"{d:.1f} km".replace(".", ",")
    return f"{d:.0f} km"


def en_pays(nom):
    """La préposition du pays : « en Belgique », « au Portugal », « aux Pays-Bas », « à Malte »."""
    if not nom or nom == "pays non précisé":
        return ""
    if nom in PAYS_AUX:
        return "aux " + nom
    if nom in PAYS_AU:
        return "au " + nom
    if nom in PAYS_A:
        return "à " + nom
    return "en " + nom


def slugifier(txt):
    n = unicodedata.normalize("NFKD", txt or "")
    n = "".join(c for c in n if not unicodedata.combining(c)).lower()
    # Sans translittération, « Причал №2 » tombait sur un slug vide puis sur « 2 » : des adresses
    # comme /ports/2-ukraine-16559.html qui ne disent rien et se ressemblent toutes.
    n = "".join(TRANSLIT.get(c, c) for c in n)
    n = re.sub(r"[^a-z0-9]+", "-", n).strip("-")
    return (n[:60].strip("-") or "port")


def echappe(txt):
    return html.escape(str(txt), quote=True)


def nombre(v):
    try:
        f = float(str(v).replace(",", "."))
        return int(f) if f == int(f) else round(f, 1)
    except (TypeError, ValueError):
        return str(v)


def nom_utile(nom):
    """Un nom qui dit quelque chose : trois caractères, et au moins une lettre.

    Un nom qui contient un chiffre doit porter quatre lettres : « Dok 3 », « C10 », « SG 53 »,
    « Boj 1 » sont des places de ponton, pas des ports — ils remplissaient la liste et faisaient des
    pages intitulées « 1 ». « Mol », « Örö », « Kai » restent : ce sont de vrais ports.
    """
    nom = " ".join(str(nom).split())
    nom = re.sub(r"\s*;\s*", " / ", nom)
    lettres = len(re.findall(r"[^\W\d_]", nom, re.U))
    if len(re.sub(r"[^\w]", "", nom, re.U)) < 3 or lettres < 1:
        return ""
    if re.search(r"\d", nom) and lettres < 4:
        return ""
    return nom


def pays_fr(code, pays_nom):
    if code in PAYS_FR:
        return PAYS_FR[code]
    if pays_nom:
        return pays_nom[:1].upper() + pays_nom[1:]
    return "pays non précisé"


def charger_alentours(conn):
    """Ce qu'il y a autour : le lieu habité le plus proche et les services utiles."""
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if "port_alentours" not in tables:
        return {}
    out = {}
    for pid, cat, nom, km, cp in conn.execute(
            "SELECT port_id, categorie, nom, km, cap FROM port_alentours"):
        out.setdefault(pid, {})[cat] = (nom, km, cp)
    return out


def lire(conn):
    """Les ports qui méritent une fiche : un nom, et au moins une information utile."""
    lieux = []
    alentours = charger_alentours(conn)
    q = ("select id, osm, nom, nom_local, pays, pays_nom, lat, lon, type, nb, tags, source, "
         "berths_emodnet from ports where nom is not null and trim(nom)<>'' "
         "and lat is not null and lon is not null")
    for (pid, osm, nom, nom_local, pays, pays_nom, lat, lon, typ, nb, tags, source, berths) in conn.execute(q):
        nom = nom_utile(nom)
        if not nom:
            continue
        attrs = []
        try:
            t = json.loads(tags) if tags else {}
        except (ValueError, TypeError):
            t = {}
        for cle, libelle in CHAMPS:
            v = t.get(cle)
            if v in (None, "", "no", "none", "unknown"):
                continue
            v = str(v)
            v = traduire(v)
            attrs.append((libelle, v))
        if berths and not any(a[0] == "Places" for a in attrs):
            attrs.insert(0, ("Places (EMODnet)", nombre(berths)))
        lieux.append({
            "id": pid, "osm": osm, "nom": nom, "nom_local": (nom_local or "").strip(),
            "pays": pays or "", "pays_nom": (pays_nom or "").strip(), "lat": float(lat),
            "lon": float(lon), "type": (typ or "lieu"), "nb": nb, "attrs": attrs,
            "source": source or "osm", "description": t.get("description", ""),
            "alt_name": str(t.get("alt_name", ""))[:200],
            "alentours": alentours.get(pid, {}),
        })
    return lieux


def voisins(lieux, n=6):
    """Pour chaque port, les n ports nommés les plus proches (grille de 0,25°, ~28 km)."""
    grille = {}
    pas = 0.25
    for i, p in enumerate(lieux):
        cle = (int(math.floor(p["lat"] / pas)), int(math.floor(p["lon"] / pas)))
        grille.setdefault(cle, []).append(i)
    out = []
    for i, p in enumerate(lieux):
        yi, xi = int(math.floor(p["lat"] / pas)), int(math.floor(p["lon"] / pas))
        cand = []
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                cand.extend(grille.get((yi + dy, xi + dx), ()))
        res = []
        for j in cand:
            if j == i:
                continue
            q = lieux[j]
            d = haversine(p["lat"], p["lon"], q["lat"], q["lon"])
            if d < 0.02:
                continue
            res.append((d, q))
        res.sort(key=lambda r: r[0])
        out.append(res[:n])
    return out


CSS = """*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:#0a1a2b;color:#e8eef4;font:16px/1.55 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif}
a{color:#7fc4e8;text-decoration:none}a:hover{text-decoration:underline}
header{border-bottom:1px solid #17334d;padding:14px 18px}header a{font-weight:600;letter-spacing:.02em}
main{max-width:820px;margin:0 auto;padding:22px 18px 60px}
nav.fil{font-size:13px;color:#8aa3b8;margin-bottom:18px}
h1{font-size:1.6em;line-height:1.25;margin:.2em 0 .1em}
.sous{color:#9fb6c9;margin:0 0 22px;font-size:.95em}
h2{font-size:1.05em;margin:32px 0 10px;padding-bottom:6px;border-bottom:1px solid #17334d;color:#cfe1ee}
p{margin:.6em 0}
table{width:100%;border-collapse:collapse;font-size:.94em}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid #14293d;vertical-align:top}
th{color:#9fb6c9;font-weight:500;width:44%}
ul{padding-left:18px}li{margin:.25em 0}
.pos{font-variant-numeric:tabular-nums;color:#cfe1ee}
.carte-haut{position:relative;margin:0 0 6px}
.carte-haut .carte{display:block;width:100%;height:clamp(260px,44vh,400px);border:1px solid #17334d;border-radius:6px;background:#0d2033}
.carte-panneau{position:absolute;z-index:800;left:12px;right:auto;bottom:12px;max-width:min(24rem,78%);background:rgba(8,22,36,.9);border:1px solid rgba(255,255,255,.18);border-radius:8px;padding:10px 12px;color:#eef3f7;box-shadow:0 8px 24px rgba(0,0,0,.45)}
.carte-panneau p{margin:0;line-height:1.35}
.carte-panneau .cp1{font-weight:600;font-size:.98em}
.carte-panneau .cp2{font-size:.86em;color:#c7d5e1;margin-top:2px}
.carte-panneau .cp3{font-size:.84em;margin-top:6px}
.carte-panneau .cp4{font-size:.76em;color:#c7d5e1;margin-top:6px;display:grid;grid-template-columns:1fr 1fr;gap:1px 10px}
.carte-panneau .sv{color:#eef3f7}
.carte-panneau .sv::before{content:'';display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--c);margin-right:5px;vertical-align:middle}
.legende{font-size:.74em;color:#8aa3b8;margin:4px 0 0;display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center}
.legende .pt{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--c);margin-right:4px}
.carte-panneau .cp3 a{color:#8fd0f5;white-space:nowrap}
@media(max-width:560px){
  .carte-panneau{left:8px;right:8px;max-width:none;bottom:8px;padding:8px 10px}
}
.pied{margin-top:44px;border-top:1px solid #17334d;padding-top:14px;font-size:13px;color:#8aa3b8}
@media(max-width:520px){th{width:40%}}
"""


# Ce qu'un marin cherche autour d'un port : du carburant, de l'eau, une cale, de l'accastillage,
# des courses, une plage. Les coordonnées viennent de `port_alentours` (calculé sur tout le relevé).
SERVICES = [("carburant", "carburant", "#f5a623"), ("eau", "eau", "#3fa9f5"),
            ("cale", "cale", "#9b59b6"), ("shipchandler", "accastillage", "#f1c40f"),
            ("supermarché", "courses", "#2ecc71"), ("plage", "plage", "#f7c9a0")]


def services_autour(pid):
    """Les points utiles les plus proches, une ligne par catégorie."""
    try:
        c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        rows = c.execute("select categorie, nom, km, lat, lon from port_alentours"
                         " where port_id=? and lat is not null", (pid,)).fetchall()
        c.close()
    except sqlite3.Error:
        return []
    ordre = {k: i for i, (k, _l, _c) in enumerate(SERVICES)}
    rows = [r for r in rows if r[0] in ordre]
    rows.sort(key=lambda r: (ordre[r[0]], r[2]))
    return rows


def indexable(p) -> bool:
    """Une fiche mérite d'être indexée si elle dit quelque chose de propre au port, en Europe.

    Mesure du 27/11/2026 : sur 18 666 ports nommés et géolocalisés, 13 970 n'ont aucune information
    propre (ni place, ni VHF, ni téléphone…). Une page qui ne donne que le nom et la position est une
    page mince : Google en ignore des milliers, et elles abîment le signal du domaine entier.

    Trois conditions, mesurées et non devinées :
    - au moins DEUX informations de contact (`CHAMPS_CONTACT`) — 2 041 fiches ;
    - au moins une information propre au port (capacité, service, exploitant, horaires) : sans elle,
      1 064 fiches n'ont qu'une adresse et un téléphone, et 80 mots n'y seraient que du remplissage ;
    - en Europe : le site vise le marché européen, les 1 224 fiches des États-Unis ne servent
      personne et font passer le domaine pour un annuaire mondial.

    Résultat au 27/11/2026 : 584 fiches indexables, 18 005 en `noindex, follow` (navigables, hors sitemap).
    Réversible : enrichir une fiche la fait remonter à la génération suivante.
    """
    libs = [k for k, _ in (p.get("attrs") or [])]
    contacts = [k for k in libs if k in CHAMPS_CONTACT]
    autres = [k for k in libs if k not in CHAMPS_CONTACT]
    return (p.get("pays") or "").upper() in EUROPE and len(contacts) >= 2 and len(autres) >= 1


# ISO 3166-1 alpha-2 pour les pays du marché. Un code absent de cette table laisse `addressCountry`
# vide plutôt que d'écrire un code à trois lettres que schema.org n'attend pas.
ALPHA2 = {
    "FRA": "FR", "NLD": "NL", "BEL": "BE", "LUX": "LU", "DEU": "DE", "AUT": "AT", "CHE": "CH",
    "ITA": "IT", "ESP": "ES", "PRT": "PT", "GRC": "GR", "HRV": "HR", "SVN": "SI", "MLT": "MT",
    "CYP": "CY", "TUR": "TR", "DNK": "DK", "SWE": "SE", "NOR": "NO", "FIN": "FI", "ISL": "IS",
    "IRL": "IE", "GBR": "GB", "POL": "PL", "CZE": "CZ", "SVK": "SK", "HUN": "HU", "ROU": "RO",
    "BGR": "BG", "EST": "EE", "LVA": "LV", "LTU": "LT", "SRB": "RS", "MNE": "ME", "ALB": "AL",
    "UKR": "UA", "MCO": "MC", "AND": "AD", "SMR": "SM", "USA": "US", "CAN": "CA",
}


def resume(texte, limite):
    """Couper une description à la fin d'une phrase, jamais au milieu d'un mot.

    Google affiche la balise description telle quelle : une phrase tronquée net (« … de toilettes. Le »)
    fait mauvaise impression dans le résultat de recherche.
    """
    texte = (texte or "").strip()
    if len(texte) <= limite:
        return texte
    coupe = texte[:limite]
    fin = max(coupe.rfind(". "), coupe.rfind("! "), coupe.rfind("? "))
    if fin >= limite // 2:
        return coupe[:fin + 1]
    return coupe.rstrip(" ,;:") + "…"


def charger_descriptifs():
    """Les notices rédigées (une par port retenu), rangées par identifiant.

    Elles vivent dans `ports-descriptions.json`, hors de la base : la base est refaite par les
    imports OSM, le texte rédigé doit y survivre. Un JSON absent vaut aucun texte.
    """
    if not DESCRIPTIFS.exists():
        return {}
    try:
        return json.loads(DESCRIPTIFS.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"descriptions illisibles ({e}) : fiches sans texte rédigé", flush=True)
        return {}


_MEDIAS = None


def charger_medias():
    """Correspondance port -> photo/webcam. Absente ou illisible : aucune fiche n'en reçoit."""
    global _MEDIAS
    if _MEDIAS is None:
        try:
            _MEDIAS = json.loads(MEDIAS.read_text(encoding="utf-8")).get("ports", {})
        except (OSError, ValueError):
            _MEDIAS = {}
    return _MEDIAS


def bloc_medias(p, aujourdhui=None):
    """Photo (avec licence, auteur, lien source) et webcam (date de relevé + lien sortant).

    Rien n'est affiché sans les champs qui le rendent légitime : une photo sans licence, sans
    auteur ou sans page source est ignorée ; une webcam sans date de vérification récente aussi.
    Jamais d'iframe : la caméra est un lien, la page ne casse pas quand elle tombe.
    """
    m = charger_medias().get(str(p["id"]))
    if not m:
        return ""
    import datetime as _dt
    auj = aujourdhui or _dt.date.today()
    out = []
    ph = m.get("photo") or {}
    if all(ph.get(k) for k in ("url", "licence", "auteur", "source")) and str(ph["url"]).startswith("https://"):
        out.append(
            f'<figure class="photo-port"><img src="{echappe(ph["url"])}" loading="lazy" width="800" '
            f'alt="{echappe(ph.get("alt") or "Port de " + p["nom"])}">'
            f'<figcaption>{echappe(ph["auteur"])}, {echappe(ph["licence"])} — '
            f'<a href="{echappe(ph["source"])}" rel="nofollow noopener" target="_blank">source</a></figcaption></figure>')
    wc = m.get("webcam") or {}
    if wc.get("url") and wc.get("verifie_le"):
        try:
            age = (auj - _dt.date.fromisoformat(wc["verifie_le"])).days
        except ValueError:
            age = None
        if age is not None and 0 <= age <= WEBCAM_VALIDITE_JOURS:
            nom_wc = wc.get("nom") or "voir l'image en direct"
            out.append(
                f'<p class="webcam-port">Webcam : <a href="{echappe(wc["url"])}" rel="nofollow noopener" '
                f'target="_blank">{echappe(nom_wc)}</a> '
                f'(lien vérifié le {date_fr(wc["verifie_le"])}).</p>')
    return "\n".join(out)


def page_fiche(p, proches, par_pays, textes=None):
    pays =pays_fr(p["pays"], p["pays_nom"])
    typ = TYPES.get(p["type"], p["type"])
    indexe = indexable(p)
    article = ARTICLES.get(typ, "un")
    pos_court = f"{abs(p['lat']):.2f}°{'N' if p['lat'] >= 0 else 'S'} {abs(p['lon']):.2f}°{'E' if p['lon'] >= 0 else 'O'}"
    titre = f"{p['nom']} ({pays}) — fiche de port : coordonnées, infos, ports proches"
    if p.get("homonyme"):
        # « Småbåtshavn (Norvège) » existe 38 fois : un titre identique sur 38 pages, c'est du
        # contenu en double aux yeux d'un moteur. La position les distingue, et c'est vrai.
        titre = f"{p['nom']} — {pos_court} ({pays}) : coordonnées, infos, ports proches"
    ville = next((v for k, v in p["attrs"] if k == "Commune"), "")
    pos_txt = f"{abs(p['lat']):.4f}° {'N' if p['lat'] >= 0 else 'S'}, {abs(p['lon']):.4f}° {'E' if p['lon'] >= 0 else 'O'}"
    proche = proches[0] if proches else None
    alt = [n.strip() for n in str(p.get("alt_name", "")).split(";") if n.strip()][:3]

    # Le chapô est calculé : deux ports voisins ne reçoivent pas la même phrase.
    ou = en_pays(pays)
    phrases = [f"{p['nom']} est {article} {typ}" + (f" {ou}" if ou else "")
               + (f", sur la commune de {ville}" if ville else "") + f", par {pos_txt}."]
    if alt:
        phrases.append("Il apparaît aussi sous le nom de " + ", ".join(alt) + ".")
    if proche:
        d, q = proche
        phrases.append(f"Le port le plus proche est {q['nom']}, à {km_fmt(d)} {au_cap(cap(p['lat'], p['lon'], q['lat'], q['lon']))}.")
    if p["attrs"]:
        libelles = [k.lower() for k, _ in p["attrs"][:3]]
        phrases.append("On y documente : " + ", ".join(libelles) + ".")
    elif not p.get("alentours"):
        phrases.append("La source ne donne ni place, ni service, ni contact : la fiche s'en tient à la position.")
    al = p.get("alentours") or {}
    lieu_proche = al.get("lieu")
    if lieu_proche and lieu_proche[0]:
        nom_l, km_l, cap_l = lieu_proche
        phrases.append(f"Le lieu habité le plus proche est {nom_l}, à {km_fmt(km_l)} {au_cap(cap_l)}.")
    # Le texte rédigé remplace le chapô de gabarit quand il existe ; sinon la fiche garde son chapô
    # calculé, ce qui laisse les pages noindex lisibles sans rien inventer.
    redige = (textes or {}).get(str(p["id"]), {}).get("texte", "").strip()
    chapeau = redige or " ".join(phrases)

    # Ce qu'il y a autour : tiré des extraits OSM du pays, avec distance et cap. C'est souvent la
    # seule information concrète d'un port dont la source ne dit rien d'autre.
    SERVICES_LIB = [("carburant", "Carburant"), ("eau", "Point d'eau"), ("cale", "Cale de mise à l'eau"),
                    ("shipchandler", "Shipchandler"), ("supermarché", "Supermarché"), ("plage", "Plage")]
    lignes_autour = []
    for cat, lib in SERVICES_LIB:
        v = al.get(cat)
        if not v:
            continue
        nom_s, km_s, cap_s = v
        texte = f"{km_fmt(km_s)} {au_cap(cap_s)}"
        if nom_s:
            texte = f"{echappe(nom_s)} — {texte}"
        lignes_autour.append(f"<tr><th>{lib}</th><td>{texte}</td></tr>")
    autour = ("<h2>Autour du port</h2><table>" + "".join(lignes_autour) + "</table>"
              if lignes_autour else "")

    lignes = []
    for lib, val in p["attrs"]:
        if lib == "Site web" and str(val).startswith("http"):
            val = f'<a href="{echappe(val)}" rel="nofollow noopener" target="_blank">{echappe(val)}</a>'
        elif lib == "Courriel" and "@" in str(val):
            val = f'<a href="mailto:{echappe(val)}">{echappe(val)}</a>'
        elif lib == "Téléphone":
            val = f'<a href="tel:{echappe(re.sub(r"[^+0-9]", "", str(val)))}">{echappe(val)}</a>'
        else:
            val = echappe(val)
        lignes.append(f"<tr><th>{echappe(lib)}</th><td>{val}</td></tr>")
    table = ("<table>" + "".join(lignes) + "</table>") if lignes else \
        ("<p>La source ne décrit pas le port lui-même. Ce qu'on trouve autour est plus bas.</p>"
         if al else
         "<p>Rien d'autre que la position n'est documenté pour ce lieu dans notre source.</p>")

    if proches:
        vl = []
        for d, q in proches:
            c = au_cap(cap(p["lat"], p["lon"], q["lat"], q["lon"]))
            vl.append(f'<li><a href="/ports/{slugifier(q["nom"] + " " + pays_fr(q["pays"], q["pays_nom"]))}'
                      f'-{q["id"]}.html">{echappe(q["nom"])}</a> — {km_fmt(d)} {c}</li>')
        liste_proches = "<ul>" + "".join(vl) + "</ul>"
    else:
        liste_proches = "<p>Aucun autre port nommé dans un rayon utile.</p>"

    meme_pays = par_pays.get(p["pays"], [])
    sans_pays = not ou
    if sans_pays:
        # Un port sans pays connu : pas de rubrique « Autres ports — pays non précisé ». On
        # enchaîne sur les ports suivants du voisinage, qui sont de vrais voisins.
        autres = [q for d, q in proches[6:14]]
        titre = f"{p['nom']} — fiche de port : coordonnées, infos, ports proches"
        rubrique = "Autres ports à proximité"
    else:
        autres = [q for q in meme_pays if q["id"] != p["id"]][:8]
        rubrique = f"Autres ports — {pays}"
    liens_pays = " · ".join(
        f'<a href="/ports/{slugifier(q["nom"] + " " + pays_fr(q["pays"], q["pays_nom"]))}-{q["id"]}.html">{echappe(q["nom"])}</a>'
        for q in autres) or ""
    ligne_pays = "" if sans_pays else \
        f'<p><a href="/ports/index.html#pays-{echappe(p["pays"] or "xx")}">{len(meme_pays)} fiches de ports {ou}</a>.</p>'
    # Pas de rubrique vide : une section « Autres ports » qui n'a personne à citer ne s'écrit pas.
    section_autres = (f"<h2>{echappe(rubrique)}</h2><p>{liens_pays}</p>{ligne_pays}"
                      if liens_pays else ligne_pays)

    osm_url = f"https://www.openstreetmap.org/{p['osm']}" if p["osm"] else ""
    spots = services_autour(p["id"])
    libelles = {k: (l, c) for k, l, c in SERVICES}
    json_pois = json.dumps([[r[3], r[4], r[0], (r[1] or libelles[r[0]][0]), round(r[2], 2)]
                            for r in spots if r[3] is not None][:24], ensure_ascii=False)
    # Une grille de deux colonnes : pas de séparateur, il ferait une case à lui seul.
    ligne_services = "".join(
        f'<span class="sv" style="--c:{libelles[r[0]][1]}">{libelles[r[0]][0]} {km_fmt(r[2])}</span>'
        for r in spots if r[0] != "plage") or ""
    # Les plus proches, pour la carte : un point gris et son nom, autour du port rouge.
    json_proches = json.dumps([[round(q["lat"], 5), round(q["lon"], 5), q["nom"]] for _d, q in proches[:12]],
                              ensure_ascii=False)
    # Le moteur de carte est choisi ici, une fois : Google Maps si la clé est posée, Leaflet sinon.
    tete_carte, script_carte = bloc_carte(p, json_pois, json_proches)
    sous = typ.capitalize() + ("" if sans_pays else f" · {pays}")
    fil = ('<a href="/">Accueil</a> › <a href="/ports.html">Ports</a> › '
           + ("" if sans_pays else f'<a href="/ports/index.html#pays-{echappe(p["pays"] or "xx")}">{echappe(pays)}</a> › ')
           + echappe(p["nom"]))
    # Ce que Google lit pour une fiche de lieu : un pays en deux lettres (ISO 3166-1 alpha-2) et un
    # téléphone à côté du nom. Écrire « DNK » ou mettre le pays dans la commune ne sert à rien.
    adresse = {"@type": "PostalAddress", "addressCountry": ALPHA2.get(p["pays"], "")}
    champs = {k: v for k, v in p["attrs"]}
    if champs.get("Commune"):
        adresse["addressLocality"] = champs["Commune"]
    if champs.get("Adresse"):
        adresse["streetAddress"] = champs["Adresse"]
    if champs.get("Code postal"):
        adresse["postalCode"] = champs["Code postal"]
    jsonld = {
        "@context": "https://schema.org", "@type": "Place",
        "name": p["nom"], "url": f"{BASE_URL}/ports/{slugifier(p['nom'] + ' ' + pays)}-{p['id']}.html",
        "address": adresse,
        "geo": {"@type": "GeoCoordinates", "latitude": round(p["lat"], 6), "longitude": round(p["lon"], 6)},
        "description": chapeau,
    }
    if champs.get("Téléphone"):
        jsonld["telephone"] = champs["Téléphone"]
    if champs.get("Site web"):
        jsonld["sameAs"] = champs["Site web"]
    return f"""<!doctype html>
<html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{echappe(titre)}</title>
<meta name="description" content="{echappe(resume(chapeau, 190))}">
{'' if indexe else '<meta name="robots" content="noindex,follow">'}
<meta property="og:title" content="{echappe(p['nom'] + ('' if sans_pays else ' (' + pays + ')'))}">
<meta property="og:description" content="{echappe(resume(chapeau, 190))}">
<meta property="og:url" content="{BASE_URL}/ports/{slugifier(p['nom'] + ' ' + pays)}-{p['id']}.html">
<meta property="og:type" content="place">
<meta property="og:image" content="{BASE_URL}/images/ports/{p['id']}.jpg" data-image-a-fournir="1">
<meta property="og:image:alt" content="Port de {echappe(p['nom'])}, {echappe(pays)}">
<link rel="canonical" href="{BASE_URL}/ports/{slugifier(p['nom'] + ' ' + pays)}-{p['id']}.html">
<link rel="stylesheet" href="/ports/fiches.css?v=2">
{tete_carte}
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head><body>
<header><a href="/ports.html">Sailing More · Ports du monde</a></header>
<main>
<nav class="fil">{fil}</nav>
<h1>{echappe(p['nom'])}</h1>
<p class="sous">{sous}</p>

<div class="carte-haut">
<div id="carte" class="carte" role="img" aria-label="Carte du port : {echappe(p['nom'])}"></div>
<div class="carte-panneau">
<p class="cp1">{echappe(p['nom'])}</p>
<p class="cp2">{typ.capitalize()}{'' if sans_pays else ' · ' + echappe(pays)} · <span class="pos">{pos_txt}</span></p>
<p class="cp4">{ligne_services}</p>
<p class="cp3"><a href="https://www.google.com/maps/dir/?api=1&amp;destination={p['lat']:.5f}%2C{p['lon']:.5f}" rel="nofollow noopener" target="_blank">Itinéraire</a> · <a href="https://www.google.com/maps/search/?api=1&amp;query={p['lat']:.5f}%2C{p['lon']:.5f}" rel="nofollow noopener" target="_blank">Google Maps</a> · <a href="https://www.openstreetmap.org/?mlat={p['lat']:.5f}&amp;mlon={p['lon']:.5f}#map=15/{p['lat']:.5f}/{p['lon']:.5f}" rel="nofollow noopener" target="_blank">OpenStreetMap</a></p>
</div>
</div>
<p class="legende"><span class="pt" style="--c:#e23a3e"></span>ce port
<span class="pt" style="--c:#f5a623"></span>carburant <span class="pt" style="--c:#3fa9f5"></span>eau
<span class="pt" style="--c:#9b59b6"></span>cale <span class="pt" style="--c:#f1c40f"></span>accastillage
<span class="pt" style="--c:#2ecc71"></span>courses <span class="pt" style="--c:#9db2c6"></span>autres ports</p>

<p>{echappe(chapeau)}</p>

{bloc_medias(p)}

<h2>Informations</h2>
{table}

{autour}

<h2>Ports les plus proches</h2>
{liste_proches}

{section_autres}

<p class="pied">Sources : OpenStreetMap et EMODnet, relevé du {date_fr(date_releve())}. Les informations
portent sur la présence d'un équipement, pas sur sa disponibilité : appelez le port avant d'y compter.
{f'<a href="{osm_url}" rel="nofollow noopener" target="_blank">Objet OpenStreetMap d\'origine</a> · ' if osm_url else ''}Une erreur ? <a class="courriel" href="/contact.html" data-a="hello" data-b="sailingmore.fr" data-sujet="Signalement fiche port — {echappe(p['nom'])}">Signalez-la</a>.</p>
{SCRIPT_COURRIEL}
</main>
{script_carte}
</body></html>
"""


_DATE = None


def date_releve():
    global _DATE
    if _DATE is None:
        try:
            c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
            r = c.execute("select max(date) from releves").fetchone()
            _DATE = r[0] if r and r[0] else "2026"
            c.close()
        except sqlite3.Error:
            _DATE = "2026"
    return _DATE


def page_index(lieux, par_pays):
    pays = sorted(par_pays.items(), key=lambda kv: -len(kv[1]))
    lignes = []
    for code, lst in pays:
        nom = pays_fr(code, lst[0]["pays_nom"])
        lignes.append(f"<tr><th><a href=\"#pays-{echappe(code or 'xx')}\">{echappe(nom)}</a></th>"
                      f"<td>{len(lst)}</td></tr>")
    blocs = []
    for code, lst in pays:
        nom = pays_fr(code, lst[0]["pays_nom"])
        liens = " · ".join(
            f'<a href="/ports/{slugifier(q["nom"] + " " + nom)}-{q["id"]}.html">{echappe(q["nom"])}</a>'
            for q in sorted(lst, key=lambda q: -q["nb"])[:60])
        blocs.append(f'<h2 id="pays-{echappe(code or "xx")}">{echappe(nom)} <span class="sous">({len(lst)})</span></h2><p>{liens}</p>')
    return f"""<!doctype html>
<html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fiches de ports par pays — Sailing More</title>
<meta name="description" content="Chaque port a sa fiche : coordonnées, places, services, contacts et ports les plus proches. {len(lieux)} ports documentés, par pays.">
<link rel="canonical" href="{BASE_URL}/ports/index.html">
<link rel="stylesheet" href="/ports/fiches.css?v=2">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
</head><body>
<header><a href="/ports.html">Sailing More · Ports du monde</a></header>
<main>
<nav class="fil"><a href="/">Accueil</a> › <a href="/ports.html">Ports</a> › Fiches</nav>
<h1>Fiches de ports</h1>
<p class="sous">{len(lieux)} ports documentés, {len(pays)} pays. Chaque fiche donne la position, ce que la
source sait du port, ce qu'il y a autour, et les ports les plus proches avec leur distance.</p>
<p><a href="/ports/escale.html"><strong>Plan B d'escale</strong></a> : votre position, votre tirant
d'eau, votre rayon — les ports atteignables avec cap et heure d'arrivée.</p>
<table>{''.join(lignes)}</table>
{''.join(blocs)}
<p class="pied">Source : OpenStreetMap et EMODnet.</p>
</main></body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--essai", type=int, default=0, help="n fiches dans cache/scratch, rien dans le site")
    ap.add_argument("--force", action="store_true", help="réécrire même les fiches inchangées")
    ap.add_argument("--base", help="autre base sqlite (test sur une copie)")
    a = ap.parse_args()

    global DB
    if a.base:
        DB = Path(a.base)

    if not DB.exists():
        sys.exit(f"base introuvable : {DB}")
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    lieux = lire(conn)
    conn.close()
    if not lieux:
        sys.exit("aucun port à publier")
    v = voisins(lieux)
    # Deux ports qui portent le même nom dans le même pays : leur titre a besoin de la position
    # pour ne pas être identique (38 « Småbåtshavn » en Norvège, 18 « Venesatama » en Finlande).
    from collections import Counter
    compte = Counter((p["nom"].lower(), p["pays"]) for p in lieux)
    for p in lieux:
        p["homonyme"] = compte[(p["nom"].lower(), p["pays"])] > 1
    par_pays = {}
    for p in lieux:
        par_pays.setdefault(p["pays"], []).append(p)
    textes = charger_descriptifs()
    retenus = [p for p in lieux if indexable(p)]
    if retenus and len(textes) < len(retenus) * 0.5:
        print(f"  attention : {len(retenus)} fiches indexables, {len(textes)} textes rédigés "
              f"— les autres gardent leur chapô de gabarit", flush=True)

    cible = Path("/opt/data/cache/scratch/ports-essai") if a.essai else SORTIE
    # Le manifeste mémorise l'empreinte des fiches écrites. Quand la règle d'indexabilité change, le
    # HTML change sans que la fiche change : `--force` est le chemin prévu pour ça, et on le rappelle
    # ici plutôt que de republier 18 000 pages identiques avec le manifeste remis à zéro.
    if not a.essai and not a.force and lieux and len(json.loads(MANIFESTE.read_text()) if MANIFESTE.exists() else {}) == 0:
        sys.exit("manifeste vide : relancer avec --force")
    manifeste = {} if a.essai else (json.loads(MANIFESTE.read_text()) if MANIFESTE.exists() else {})
    neuf = dict(manifeste)
    ecrites = inchangees = 0
    lot = lieux[: a.essai] if a.essai else lieux
    for i, p in enumerate(lot):
        pays = pays_fr(p["pays"], p["pays_nom"])
        rel = f"{slugifier(p['nom'] + ' ' + pays)}-{p['id']}.html"
        contenu = page_fiche(p, v[i], par_pays, textes)
        dest = cible / rel
        empreinte = hashlib.sha1(contenu.encode("utf-8")).hexdigest()
        if not a.force and neuf.get(str(p["id"])) == empreinte and dest.exists():
            inchangees += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(contenu, encoding="utf-8")
        neuf[str(p["id"])] = empreinte
        ecrites += 1
        if ecrites % 2000 == 0:
            print(f"  {ecrites} fiches écrites…", flush=True)

    if not a.essai:
        (cible / "fiches.css").write_text(CSS, encoding="utf-8")
        (cible / "index.html").write_text(page_index(lieux, par_pays), encoding="utf-8")
        # Une fiche dont le port a été fusionné ne doit pas rester en ligne : on efface les pages
        # que le manifeste ne connaît plus (une fusion a gardé l'autre nom, la page est morte).
        gardees = {f"{slugifier(p['nom'] + ' ' + pays_fr(p['pays'], p['pays_nom']))}-{p['id']}.html"
                   for p in lieux}
        supprimees = 0
        for vieille in cible.glob("*.html"):
            if vieille.name not in gardees and vieille.name != "index.html":
                vieille.unlink()
                supprimees += 1
        if supprimees:
            print(f"  {supprimees} fiches périmées effacées")
        MANIFESTE.parent.mkdir(parents=True, exist_ok=True)
        MANIFESTE.write_text(json.dumps(neuf), encoding="utf-8")
        # La carte (ports.html) liste des ports et renvoie vers leur fiche : elle a besoin du même
        # nom de fichier que celui écrit ici. Une seule source pour cette vérité, sinon un slug
        # recalculé ailleurs donne des liens morts.
        pages = {str(p["id"]): f"{slugifier(p['nom'] + ' ' + pays_fr(p['pays'], p['pays_nom']))}-{p['id']}.html"
                 for p in lieux}
        (MANIFESTE.parent / "ports-fiches-pages.json").write_text(json.dumps(pages), encoding="utf-8")
        # La couche de langue (tâche 42) se repose sur tout ce qui vient d'être écrit : un seul écrivain,
        # ports_i18n. Idempotent : une page déjà à jour n'est pas réécrite.
        import ports_i18n
        _vues, _posees, rates = ports_i18n.appliquer(cible.parent)
        if rates:
            print(f"  attention : {len(rates)} pages sans couche de langue, ex. {rates[0]}")
    print(f"fiches écrites {ecrites}, inchangées {inchangees}, total {len(lot)} ports, "
          f"{len(par_pays)} pays → {cible}")


if __name__ == "__main__":
    main()
