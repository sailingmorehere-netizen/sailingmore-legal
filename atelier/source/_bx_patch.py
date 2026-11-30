"""Retouches ponctuelles du générateur et de l'importeur (tâche 19, 30/11/2026). Échoue si un motif manque."""
from pathlib import Path
ICI = Path(__file__).resolve().parent


def patch(nom, paires):
    f = ICI / nom
    s = f.read_text(encoding="utf-8")
    for a, b in paires:
        assert s.count(a) >= 1, (nom, a)
        s = s.replace(a, b, 1)
    f.write_text(s, encoding="utf-8")


def bloc(nom, debut, fin, neuf):
    f = ICI / nom
    s = f.read_text(encoding="utf-8")
    i, j = s.index(debut), s.index(fin)
    f.write_text(s[:i] + neuf + s[j:], encoding="utf-8")


patch("fiches_bateaux_import.py", [(
    '    constructeurs = ["Bénéteau"', '    nom = re.sub(r"^Beneteau\\b", "Bénéteau", nom)\n    constructeurs = ["Bénéteau"')])

patch("fiches_bateaux.py", [
    ("""SEUIL : 8 champs sur 10 remplis (nom, constructeur, architecte, loa_m, beam_m, draft_min_m,
deplacement_kg, production_debut — les 8 champs nommés par Nicolas), au moins 5 sources distinctes
(couples URL + citation, avec date) et confiance différente de « basse ».
""", """SEUIL (ordre de Nicolas, 26/11/2026 au soir) : nom + constructeur + 5 cotes chiffrées, chacune avec son URL
et sa date. Une valeur sans source ne compte pas. Une divergence ne bloque pas : elle s'écrit.
Les fiches `origine = wikipedia-en` viennent de scripts/fiches_bateaux_import.py.
"""),
    ('DATE = "2026-11-26"\nCHAMPS = ["nom", "constructeur", "architecte", "loa_m", "beam_m", "draft_min_m", "deplacement_kg", "production_debut"]\nCHAMPS_MIN = 8\nSOURCES_MIN = 5\n',
     'DATE = "2026-11-30"\nCOTES = ["loa_m", "hull_length_m", "lwl_m", "beam_m", "draft_min_m", "draft_max_m", "deplacement_kg", "lest_kg",\n         "tirant_air_m", "voilure_m2", "gv_m2", "genoese_m2"]\nCOTES_MIN = 5\n'),
])

bloc("fiches_bateaux.py", "def evaluer(", "def images_valides(", '''def cotes_sourcees(b: dict) -> set[str]:
    src = {s.get("champ") for s in sources_distinctes(b)}
    out = {c for c in COTES if b.get(c) not in (None, "") and c in src}
    if b.get("draft_min_m") == b.get("draft_max_m"):
        out.discard("draft_max_m")      # la même valeur ne compte pas deux fois
    return out


def evaluer(b: dict) -> tuple[bool, str]:
    if not (b.get("nom") and b.get("constructeur")):
        return False, "nom ou constructeur absent"
    n = len(cotes_sourcees(b))
    if n < COTES_MIN:
        return False, f"{n} cotes sourcées (seuil {COTES_MIN})"
    return True, ""


''')

bloc("fiches_bateaux.py", "def texte(b: dict)", 'CSS = """', '''def texte_releve(b: dict) -> str:
    """Fiches importées : une phrase par cote présente, rien d'affirmé sur ce que la source ne dit pas."""
    g = b.get("genre")
    genre = {"monocoque": "voilier " + lien(LEX["monocoque"], "monocoque"),
             "catamaran": lien("lexique/catamaran.html", "catamaran"),
             "trimaran": lien("lexique/trimaran.html", "trimaran")}.get(g, "voilier")
    s = f'<p>Le {e(b["nom"])} est un {genre} de {m(b["loa_m"])} hors-tout, construit par {e(b["constructeur"])}'
    if b.get("architecte"):
        s += f' sur un dessin de {e(b["architecte"])}'
    s += "."
    if b.get("production_debut"):
        s += f' La source le date de {b["production_debut"]}.'
    if b.get("beam_m"):
        s += f' Sa largeur est de {m(b["beam_m"])}.'
    p = [s + "</p>"]
    q = []
    lo, hi = b.get("draft_min_m"), b.get("draft_max_m")
    if lo or hi:
        v = f"de {m(lo)} à {m(hi)}" if lo and hi and lo != hi else f"de {m(lo or hi)}"
        pos = f' ({b["tirant_position"]})' if b.get("tirant_position") else ""
        q.append(f'Le {lien(LEX["tirant"], "tirant d’eau")} relevé est {v}{pos}.')
    if b.get("deplacement_kg"):
        q.append(f'Le {lien(LEX["deplacement"], "déplacement")} annoncé est de {kg(b["deplacement_kg"])}, soit {kg_par_m(b)} kg '
                 f'par mètre de longueur hors-tout (calcul simple sur les cotes).')
    if b.get("lest_kg"):
        part = f', soit {round(100 * b["lest_kg"] / b["deplacement_kg"])} % du déplacement' if b.get("deplacement_kg") else ""
        q.append(f'Le {lien(LEX["lest"], "lest")} pèse {kg(b["lest_kg"])}{part}.')
    q.append(f'Les mots de cette fiche sont expliqués dans le cours {lien(C_BATEAU, "Le bateau et son vocabulaire")}.')
    p.append("<p>" + " ".join(q) + "</p>")
    return "".join(p)


def texte(b: dict) -> str:
    if b.get("origine") == "wikipedia-en":
        return texte_releve(b)
    course = b["slug"] in COURSE
    genre = (lien(LEX["course"], "voilier de course-croisière") if course else lien(LEX["croisiere"], "voilier de croisière"))
    dessin = f' dessiné par {e(b["architecte"])},' if b.get("architecte") else ""
    prod = f' et {phrase_prod(b)}' if b.get("production_debut") else ""
    p = [f'<p>Le {e(b["nom"])} est un {genre} de {m(b["loa_m"])} hors-tout{dessin} '
         f'construit par {e(b["constructeur"])}{prod}. Sa largeur maximale est de {m(b["beam_m"])}.</p>',
         f'<p>Côté {lien(LEX["tirant"], "tirant d’eau")}, {phrase_tirant(b)} : c’est ce chiffre qui décide des fonds où l’on peut '
         f'mouiller ou entrer au port. Son {lien(LEX["deplacement"], "déplacement")} annoncé est de {kg(b["deplacement_kg"])}, '
         f'soit {kg_par_m(b)} kg par mètre de longueur hors-tout (calcul simple sur les cotes ci-dessous, sans longueur de flottaison).</p>',
         f'<p>La {lien(LEX["quille"], "quille")} et son lest fournissent la stabilité : plus le lest est bas, moins le bateau '
         f'gîte sous la risée. Pour la conduite, le cours '
         f'{lien(C_REGLER, "Régler les voiles et manœuvrer")} dit quand choquer ou prendre un ris, et '
         f'le cours sur la météo comment lire le vent avant de sortir.</p>']
    if course:
        p.append(f'<p>Ce modèle se retrouve en régate : voir le calendrier des {lien("regates.html", "régates")} et les '
                 f'{lien("regles-de-course.html", "règles de course")} qui s’y appliquent.</p>')
    return "".join(p)


''')

bloc("fiches_bateaux.py", "def fiche(b: dict, tous", "# ───────────────────────────────────────────────────────── lien retour", '''def m2(x: float) -> str:
    return f"{x:.2f}".replace(".", ",") + " m²"


def fiche(b: dict, tous: list[dict]) -> str:
    nom = b["nom"]
    titre = f"{nom} : fiche technique, cotes et dimensions — SailingMore"
    resume = [f"longueur {m(b['loa_m'])}"] if b.get("loa_m") else []
    if b.get("beam_m"):
        resume.append(f"largeur {m(b['beam_m'])}")
    if b.get("deplacement_kg"):
        resume.append(f"déplacement {kg(b['deplacement_kg'])}")
    desc = f"{nom} ({b['constructeur']}) : {', '.join(resume)}. Chaque cote est sourcée et datée."
    lg = lambda x: f"{m(x)} · {ft(x)}"
    releve = b.get("origine") == "wikipedia-en"
    unique = "Tirant d’eau" + (f" ({b['tirant_position']})" if b.get("tirant_position") else "")
    deux = b.get("draft_min_m") and b.get("draft_max_m")
    constructeur = e(b["constructeur"])
    if b.get("autres_constructeurs"):
        constructeur += f'<br><span class="d">aussi : {e(", ".join(b["autres_constructeurs"]))}</span>'
    lignes = [("Constructeur", constructeur, "constructeur"),
              ("Architecte", e(b["architecte"]) if b.get("architecte") else None, "architecte")]
    for champ, nom_ligne, forme in (
            ("loa_m", "Longueur hors-tout", lg), ("hull_length_m", "Longueur de coque", lg), ("lwl_m", "Longueur à la flottaison", lg),
            ("beam_m", "Largeur (bau maxi)", lg),
            ("draft_min_m", "Tirant d’eau mini" if deux or not releve else unique, lg),
            ("draft_max_m", "Tirant d’eau maxi" if deux or not releve else unique, lg),
            ("tirant_air_m", "Tirant d’air", lg), ("deplacement_kg", "Déplacement", kg), ("lest_kg", "Lest", kg),
            ("voilure_m2", "Voilure totale", m2), ("gv_m2", "Grand-voile", m2), ("genoese_m2", "Voile d’avant", m2)):
        lignes.append((nom_ligne, forme(b[champ]) if b.get(champ) else None, champ))
    if b.get("production_debut"):
        lignes.append(("Année relevée" if releve else "Début de production", str(b["production_debut"]), "production_debut"))
    if not releve:
        lignes.append(("Fin de production", str(b["production_fin"]) if b.get("production_fin") else "non publié", None))
    tab = "".join(f'<tr><th scope="row">{k}</th>{cellule(b, c, v) if c else f"<td>{v}</td>"}</tr>' for k, v, c in lignes if v)
    div = ""
    if b.get("divergences"):
        div = "<h2>Écarts entre les sources</h2><ul>" + "".join(f"<li>{e(ecart(x))}</li>" for x in b["divergences"]) + "</ul>"
    ims = ""
    for i in images_valides(b):
        lic = e(i.get("licence_detail") or i["licence"])
        if i.get("licence_url"):
            lic = f'<a href="{e(i["licence_url"])}" rel="nofollow noopener">{lic}</a>'
        ims += (f'<figure><img src="../{e(i["fichier"])}" alt="{e(nom)}" loading="lazy">'
                f'<figcaption>{e(i["auteur"])}, {lic} — <a href="{e(i["url_source"])}" rel="nofollow noopener">source</a>, {e(i["date"])}</figcaption></figure>')
    corps = texte(b)
    # maillage : 3 à 8 liens contextuels en tout (texte + autres bateaux)
    place = max(1, min(4, 8 - corps.count("<a href")))
    ecart_m = lambda x: (abs(x["loa_m"] - b["loa_m"]), x["slug"])
    meme = sorted((x for x in tous if x["constructeur"] == b["constructeur"] and x["slug"] != b["slug"]), key=ecart_m)[:place // 2]
    pris = {x["slug"] for x in meme} | {b["slug"]}
    voisins = sorted((x for x in tous if x["slug"] not in pris), key=ecart_m)[:place - len(meme)]
    def li(x): return f'<li><a href="{x["slug"]}.html">{e(x["nom"])}</a> <span class="d">{m(x["loa_m"])}</span></li>'
    suite = ""
    if meme:
        suite += "<h2>Même chantier</h2><ul>" + "".join(li(x) for x in meme) + "</ul>"
    if voisins:
        suite += "<h2>Tailles voisines</h2><ul>" + "".join(li(x) for x in voisins) + "</ul>"
    fiab = f'Fiabilité de la relève : {e(b.get("confiance") or "moyenne")}.'
    if releve:
        fiab += (" Cotes reprises de l’encadré technique de Wikipédia en anglais (CC-BY-SA), converties en unités métriques ;"
                 " elles ne sont pas vérifiées auprès du chantier.")
    return (tete(titre, desc, f"bateaux/{b['slug']}.html",
                 [("SailingMore", f"{URL}/"), ("Fiches bateaux", f"{URL}/bateaux/"), (nom, f"{URL}/bateaux/{b['slug']}.html")])
            + f'<a class="retour" href="./">← Toutes les fiches bateaux</a>\\n<h1>{e(nom)}</h1>\\n{corps}{ims}\\n'
            + f"<h2>Cotes</h2><table>{tab}</table>{div}"
            + f'<p class="src">{fiab}</p>{suite}\\n'
            + f'<hr><p class="src">Relevé du {e(b.get("releve_le", "2026-11-23"))} · valeurs reprises telles que publiées, jamais estimées · '
              f'<a href="../mentions-legales.html">Mentions légales</a></p>\\n</div>' + FIN)


def ecart(x) -> str:
    if isinstance(x, str):
        return x
    return f'{x.get("champ", "")} : {" ; ".join(map(str, x.get("valeurs", [])))}. {x.get("commentaire", "")}'.strip()


def sommaire(pub: list[dict]) -> str:
    chantiers = sorted({x["constructeur"] for x in pub}, key=str.casefold)
    ancre = {c: f"c{i}" for i, c in enumerate(chantiers)}
    gros = [c for c in chantiers if sum(x["constructeur"] == c for x in pub) >= 10]
    out = ['<p class="d">Principaux chantiers : ' + " · ".join(f'<a href="#{ancre[c]}">{e(c)}</a>' for c in gros) + "</p>"]
    for ch in chantiers:
        g = sorted((x for x in pub if x["constructeur"] == ch), key=lambda x: (x["loa_m"], x["nom"]))
        out.append(f'<h2 id="{ancre[ch]}">{e(ch)}</h2><ul>' + "".join(
            f'<li><a href="{x["slug"]}.html">{e(x["nom"])}</a> <span class="d">{m(x["loa_m"])}</span></li>' for x in g) + "</ul>")
    return (tete("Fiches bateaux : cotes et dimensions des voiliers — SailingMore",
                 f"{len(pub)} fiches techniques de voiliers : longueur, largeur, tirant d’eau, déplacement, chaque cote sourcée.",
                 "bateaux/", [("SailingMore", f"{URL}/"), ("Fiches bateaux", f"{URL}/bateaux/")])
            + f'<a class="retour" href="../bateaux.html">← Nomenclature des bateaux</a>\\n<h1>Fiches bateaux</h1>\\n'
              f'<p>{len(pub)} voiliers, rangés par chantier puis par taille. Chaque cote porte sa source, sa citation et sa date. '
              f'Les mots techniques renvoient au {lien("lexique.html", "lexique")} et au {lien("cours.html", "cours")}.</p>\\n'
            + "".join(out) + '\\n</div>' + FIN)


def sitemap(pub: list[dict]) -> str:
    u = "".join(f"  <url><loc>{URL}/bateaux/{b['slug']}.html</loc><lastmod>{DATE}</lastmod></url>\\n" for b in pub)
    return ('<?xml version="1.0" encoding="UTF-8"?>\\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\\n' + u + "</urlset>\\n")


''')

patch("fiches_bateaux.py", [(
    '    r = poser_retours(pub, site)\n',
    '    # les liens retour du lexique et du cours restent sur la sélection relevée à la main\n    r = poser_retours([b for b in pub if b.get("origine") != "wikipedia-en"], site)\n')])
print("retouches posées")
