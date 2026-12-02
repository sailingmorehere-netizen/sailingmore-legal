"""Patch unique, tâche 70 (page régates). Chaque remplacement doit trouver sa cible exactement une fois."""
from pathlib import Path

p = Path(__file__).resolve().parent / "regates_page.py"
s = p.read_text(encoding="utf-8")


def r(vieux, neuf):
    global s
    assert s.count(vieux) == 1, (s.count(vieux), vieux[:70])
    s = s.replace(vieux, neuf)


def entre(debut, fin, neuf):
    """Remplace de `debut` (inclus) à `fin` (exclu)."""
    global s
    assert s.count(debut) == 1 and s.count(fin) == 1, (debut[:50], fin[:50])
    a, b = s.index(debut), s.index(fin)
    assert a < b
    s = s[:a] + neuf + s[b:]


# 1. positions
entre("# regates.json ne porte pas de coordonnées", '_LIEUX_TXT = """',
      "# regates.json ne porte pas de coordonnées : on les déduit ici de la ville (table ci-dessous, puis cache\n"
      "# géocodé). Une ville inconnue n'a AUCUNE position sur la page des régates : l'épreuve reste dans la\n"
      "# liste, sans distance (02/12/2026). Pour ajouter un port : une entrée « nom lat lon » (nom sans accent,\n"
      "# en minuscules).\n")
r("# Centre approximatif des pays, quand la ville est absente de la table. Marqué « ~ » dans la page.\n",
  "# Centre approximatif des pays : sert à la seule page des stages, qui le signale. Jamais aux régates.\n")
entre("def position(e: dict) -> tuple[float, float, bool] | None:", 'CSS = """\n:root',
      '''def position(e: dict, centre_pays: bool = True) -> tuple[float, float, bool] | None:
    """(lat, lon, approximative) d'un lieu, ou None. La page des régates appelle avec
    `centre_pays=False` : ville non résolue = None. Le repli « centre du pays » ne reste que pour
    `stages_page`, qui le marque « ~ » et l'écarte de ses offres proches."""
    m = _LIEUX_RE.search(_sans_accent(e.get("ville", "")))
    if m:
        return (*_LIEUX[m.group(1)], False)
    c = _coords_osm().get(regates_lieux_cle(e.get("ville", "")))
    if c:
        return (c[0], c[1], False)
    c = _PAYS_CENTRE.get(e.get("pays") or "") if centre_pays else None
    return (*c, True) if c else None


def _mots(s: str) -> str:
    return " ".join(_sans_accent(s).replace("-", " ").split())


def ville_dans_club(ville: str, club: str) -> bool:
    """Le nom du club dit déjà la ville : mot entier, casse, accents et traits d'union ignorés."""
    v = _mots(ville)
    return bool(v and club and re.search(r"(?<![a-z])" + re.escape(v) + r"(?![a-z])", _mots(club)))


def lieu_ligne(e: dict) -> str:
    """La ligne sous le nom de la régate : le club une seule fois, la ville devant s'il ne la dit pas."""
    ville, club = e.get("ville") or "", e.get("club") or ""
    if club and ville_dans_club(ville, club):
        ville = ""
    return " · ".join(x for x in (ville, club) if x)


''')
r("        pos = position(e)\n", "        pos = position(e, centre_pays=False)\n")
r('            # Position pour « près de moi » : lat/lon arrondis, `ap` = centre du pays faute de ville connue.\n'
  '            **({"lat": round(pos[0], 2), "lon": round(pos[1], 2), "ap": pos[2]} if pos else {}),\n',
  '            # Position pour « près de moi » : lat/lon arrondis, seulement si la ville est résolue.\n'
  '            **({"lat": round(pos[0], 2), "lon": round(pos[1], 2)} if pos else {}),\n'
  '            # `vd` : le club dit déjà la ville, la ligne ne la répète pas.\n'
  '            **({"vd": 1} if ville_dans_club(e["ville"], e["club"]) else {}),\n')
r('        "centres": {c: list(v) for c, v in _PAYS_CENTRE.items()},\n', "")

# 2. hiérarchie
r("""body .ou{order:-1;margin:0;font-size:.85rem}
body .ou .vil{color:#0b1220;font-size:1rem;font-weight:700}
body .titre{color:#26304a;font-size:.92rem;margin-top:.1rem}
""", """body .titre{color:#0b1220;font-size:1.05rem;font-weight:700;margin:0}
body .ou{margin:.1rem 0 0;font-size:.8rem;color:#5f6880;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;max-width:100%}
body .ou .vil{color:#5f6880;font-size:.8rem;font-weight:400}
""")
r("body .epreuve{grid-template-columns:9.5rem 1fr auto;", "body .epreuve{grid-template-columns:9.5rem minmax(0,1fr) auto;")
r("  body .epreuve{grid-template-columns:1fr}\n", "  body .epreuve{grid-template-columns:minmax(0,1fr)}\n")

# 3. HTML réel (sans JavaScript)
entre('        lieu = e["ville"] or ""\n        classes = ", ".join', '        lien = (f\'<a href="{x(e["lien"])}"',
      '        lieu, pays = lieu_ligne(e), e["pays_fr"] or ""\n'
      '        classes = ", ".join(c for c in e["classes"] if c)\n'
      '        sous = f\'<span class="vil">{x(lieu)}</span>\' + (" · " if lieu and pays else "") + x(pays)\n'
      '        if classes:\n'
      '            classes = f\'<div class="tags"><span class="tag">classe : {x(classes)}</span></div>\'\n')
r("""            f'<div class="ou"><span class="vil">{x(lieu)}</span> · {x(e["pays_fr"] or "")}</div></div>'
""", """            f'<div class="ou">{sous}</div>{classes}</div>'
""")

# 3. ligne côté JavaScript
r("        var lieu = [e.ville, e.club].filter(Boolean).join(' · ') || e.pays_fr;\n",
  "        var lieu = [e.vd ? '' : e.ville, e.club].filter(Boolean).map(casse).join(' · ') || e.pays_fr;\n")
r("""'<span class="vil">' + casse(lieu) + '</span>'""", """'<span class="vil">' + lieu + '</span>'""")

# 4. tri : tranches de distance, puis date
entre("    if(etat.moi){\n      gardes.forEach(function(e){ e.km", "    var groupes = [], vus = {};",
      """    if(etat.moi){
      gardes.forEach(function(e){ e.km = (e.lat === undefined) ? null : km(etat.moi, e); });
      // Distances comparables = même tranche de 50 km ; dans la tranche, la date la plus proche d'abord.
      var tranche = function(e){ return e.km === null ? 1e9 : Math.floor(e.km / TRANCHE_KM); };
      gardes = gardes.slice().sort(function(a,b){
        var ta = tranche(a), tb = tranche(b);
        if(ta !== tb) return ta - tb;
        if(a.debut !== b.debut) return a.debut < b.debut ? -1 : 1;
        return (a.km || 0) - (b.km || 0);
      });
    }
""")
r("  function dessine(){\n    var gardes", "  var TRANCHE_KM = 50;\n  function dessine(){\n    var gardes")
r("""(e.ap ? '~' : '') + Math.round(e.km) + ' km</span>'""", """Math.round(e.km) + ' km</span>'""")
r("      var p = gardes[0];\n",
  "      var p = gardes.reduce(function(m, e){ return e.km !== null && (!m || e.km < m.km) ? e : m; }, null);\n")
r("      msgProche.innerHTML = (p && p.km !== null)\n", "      msgProche.innerHTML = p\n")
r("""replace('{d}', (p.ap ? '~' : '') + Math.round(p.km))""", """replace('{d}', Math.round(p.km))""")
r("        lat: e.lat, lon: e.lon, ap: e.ap, champ:", "        lat: e.lat, lon: e.lon, champ:")

# six langues : libellé du tri et note « près de moi »
for tri_v, tri_n, note_v, note_n in (
    ("Du plus proche au plus lointain", "Les plus proches d\\'abord, puis par date",
     "« ~ » = distance approximative (centre du pays).", "Une épreuve sans lieu précis n\\'a pas de distance : elle est en fin de liste."),
    ("Vom nächsten zum entferntesten", "Die nächsten zuerst, dann nach Datum",
     "„~“ = ungefähre Entfernung (Landesmitte).", "Veranstaltungen ohne genauen Ort haben keine Entfernung und stehen am Ende der Liste."),
    ("Nearest first", "Nearest first, then by date",
     "“~” = approximate distance (country centre).", "A race without an exact place has no distance: it is at the end of the list."),
    ("Dal più vicino al più lontano", "Prima le più vicine, poi per data",
     "«~» = distanza approssimativa (centro del paese).", "Una regata senza luogo preciso non ha distanza: è in fondo all\\'elenco."),
    ("De la más cercana a la más lejana", "Primero las más cercanas, luego por fecha",
     "«~» = distancia aproximada (centro del país).", "Una regata sin lugar preciso no tiene distancia: va al final de la lista."),
    ("Da mais próxima à mais distante", "Primeiro as mais próximas, depois por data",
     "«~» = distância aproximada (centro do país).", "Uma regata sem local preciso não tem distância: fica no fim da lista."),
):
    r(f"tri:'{tri_v}'", f"tri:'{tri_n}'")
    r(note_v, note_n)

# plus de position devinée d'après le fuseau horaire : refus = ordre des dates
entre("  // Fuseau horaire → pays (codes de regates.json).", "  var msgProche = document.getElementById('proche-msg');", "")
entre("      }, function(){\n        btnProche.disabled = false;\n        // Position refusée", "      }, {enableHighAccuracy:false",
      "      }, function(){\n        // Position refusée : aucune position devinée, la liste reste par date.\n"
      "        btnProche.disabled = false;\n        msgProche.textContent = G.refus;\n")

# note sous la carte, par la surcharge de textes prévue par la brique (qui n'est pas touchée)
r("  var carte = CarteEpreuves.creer({});\n", """  var NOTE_CARTE = {
    fr:'{n} sur la carte, {m} sans lieu précis (dans la liste ci-dessous, sans distance).',
    en:'{n} on the map, {m} without an exact place (in the list below, with no distance).',
    de:'{n} auf der Karte, {m} ohne genauen Ort (in der Liste unten, ohne Entfernung).',
    it:'{n} sulla mappa, {m} senza luogo preciso (nell\\'elenco qui sotto, senza distanza).',
    es:'{n} en el mapa, {m} sin lugar preciso (en la lista de abajo, sin distancia).',
    pt:'{n} no mapa, {m} sem local preciso (na lista abaixo, sem distância).'
  };
  var textesCarte = {};
  Object.keys(NOTE_CARTE).forEach(function(l){ textesCarte[l] = {compte: NOTE_CARTE[l]}; });
  var carte = CarteEpreuves.creer({textes: textesCarte});
""")
p.write_text(s, encoding="utf-8")
print("ok")
