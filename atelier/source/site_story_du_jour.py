"""La story du jour arrive sur le site dès qu'elle est publiée.

Nicolas, 20/11/2026 : « dès que tu as publié le truc de la journée, boum tu le mets sur le site ».
Trois choses sont écrites, dans cet ordre :

  `carte_du_jour(jour)`    la feuille d'ouverture du lot tenue en éventail, avec la feuille qui
                           annonce la date au centre et devant (`story_eventail.ventail`) —
                           `stories/<jour>/eventail.jpg` ;
  `mettre_le_jour(jour)`   la page `stories/<jour>.html` : l'éventail en tête, les feuilles du lot
                           dessous dans l'ordre de la soirée, puis leurs JPEG et la tuile
                           `stories/d-<jour>.jpg` pour la bande de l'accueil ;
  `envoyer(jour)`          un seul commit sur le dépôt Pages : la page, l'éventail, les feuilles,
                           la tuile et l'accueil réécrit.

La bande de l'accueil empile ses tuiles de la plus récente à la plus ancienne et n'affiche que celles
qui existent : `--appliquer` ne peut pas effacer une tuile qu'un autre build n'a pas écrite.

    python3 scripts/site_story_du_jour.py --verifier                 # ce qui partirait
    python3 scripts/site_story_du_jour.py --ouvrir                   # l'éventail seul, pour le voir
    python3 scripts/site_story_du_jour.py --appliquer                # écrire, sans envoyer
    python3 scripts/site_story_du_jour.py --appliquer --publier      # écrire et envoyer
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, "/opt/data/opt/pylibs")
sys.path.insert(0, "/opt/data/scripts")

from PIL import Image  # noqa: E402

import accueil_site as A  # noqa: E402
import site_blocks  # noqa: E402
import story_eventail  # noqa: E402

RACINE = Path("/opt/data")
RHUM = RACINE / "cache/rhum"
SITE = RHUM / "site"
JOURNAL = RHUM / "feuilles-hebergees.jsonl"
PARIS = ZoneInfo("Europe/Paris")

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS_COURT = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST",
              "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
JOURS_COURT = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]


def jour_de(chemin: str) -> str:
    return chemin.split("/")[1].replace("pub-story-", "")[:10]


def feuilles_du_jour(jour: str) -> list[dict]:
    """Les feuilles d'un lot, dans l'ordre du lot, avec leur fichier local."""
    if not JOURNAL.exists():
        return []
    lignes = [json.loads(l) for l in JOURNAL.read_text(encoding="utf-8").splitlines() if l.strip()]
    vues, sortie = set(), []
    for ligne in lignes:
        chemin = ligne.get("chemin", "")
        if jour_de(chemin) != jour or chemin in vues:
            continue
        vues.add(chemin)
        dossier, nom = chemin.split("/")[1], chemin.split("/")[2]
        base = RHUM / dossier.rsplit("-", 1)[0]
        local = base / nom
        if not local.exists():
            local = local.with_suffix(".png")
        if local.exists():
            sortie.append({"nom": nom, "fichier": local, "quand": ligne.get("quand", "")})
    return sortie


def _date_longue(jour: str) -> str:
    d = datetime.strptime(jour, "%Y-%m-%d")
    return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]} {d.year}"


def _date_courte(jour: str) -> str:
    d = datetime.strptime(jour, "%Y-%m-%d")
    return f"{JOURS[d.weekday()].capitalize()} {d.day} {MOIS[d.month - 1]}"


def _chapeau(jour: str, cartes: int) -> tuple[str, str]:
    """Le chapeau de l'éventail, dans la langue des fiches : « THURSDAY 19 NOVEMBER 2026 ».

    Le nombre de cartes se lit, il ne s'écrit pas : « in 5 cards » était figé depuis le gabarit à cinq
    feuilles, et un lot de sept affichait encore cinq cartes au-dessus d'un éventail de sept
    (vu le 20/11/2026). `cartes` est ce que l'éventail tient vraiment.
    """
    d = datetime.strptime(jour, "%Y-%m-%d")
    return (f"{JOURS_COURT[d.weekday()]} {d.day} {MOIS_COURT[d.month - 1]} {d.year}",
            f"Your evening, in {cartes} cards")


def carte_du_jour(jour: str, feuilles: list[dict]) -> Path | None:
    """La feuille d'ouverture en éventail, la date au centre et devant.

    Cinq fiches au plus : c'est la forme qui tient dans la largeur (une fiche 9:16 qui pivote par le
    bas balaie 0,28 × sa hauteur par degré). Le lot garde ses feuilles dans l'ordre de la soirée, donc
    la première — celle qui annonce la date — est celle que l'éventail met au centre.
    """
    if not feuilles:
        return None
    dossier = SITE / "stories" / jour
    dossier.mkdir(parents=True, exist_ok=True)
    cible = dossier / "eventail.jpg"
    sources = [f["fichier"] for f in feuilles[:5]]
    if cible.exists() and all(cible.stat().st_mtime >= s.stat().st_mtime for s in sources):
        return cible
    story_eventail.ventail(sources, cible, _chapeau(jour, len(sources)), larg=600, angle_max=20,
                           ecart=120, haut=420)
    Image.open(cible).convert("RGB").save(cible, quality=88, optimize=True)
    return cible


def page_du_jour(jour: str, feuilles: list[dict], eventail: Path | None) -> str:
    """La page du jour : l'éventail en tête, puis les feuilles une à une, dans l'ordre de la soirée."""
    cartes = "".join(
        f'<a class="feuille" href="{html.escape(jour)}/{html.escape(f["nom"].replace(".png", ".jpg"))}" '
        f'target="_blank" rel="noopener">'
        f'<img src="{html.escape(jour)}/{html.escape(f["nom"].replace(".png", ".jpg"))}" '
        f'alt="Feuille {i + 1} de la story du {jour}" loading="lazy">'
        f'<span class="num">{i + 1}</span></a>'
        for i, f in enumerate(feuilles))
    ouverture = (f'<figure class="ouverture"><img src="{html.escape(jour)}/eventail.jpg" '
                 f'alt="Les {min(5, len(feuilles))} premières feuilles du {_date_longue(jour)} '
                 f'tenues en éventail">'
                 f'<figcaption>{_date_courte(jour)}, en {len(feuilles)} feuilles.</figcaption>'
                 f'</figure>') if eventail else ""
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>La story du {_date_longue(jour)} — Sailing More</title>
<meta name="description" content="Les {len(feuilles)} feuilles de la story du {_date_longue(jour)} : classements, écarts et photos du jour.">
<meta property="og:image" content="{html.escape(jour)}/eventail.jpg">
<style>
  body{{margin:0;background:#071c31;color:#eef1f4;
    font-family:system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;line-height:1.6;
    -webkit-font-smoothing:antialiased}}
  .page{{max-width:72rem;margin:0 auto;padding:3.4rem 1.4rem 4rem}}
  a.retour{{color:#8d9298;text-decoration:none;font-size:.64rem;letter-spacing:.14em;
    text-transform:uppercase;font-weight:500}}
  h1{{font-size:clamp(1.8rem,5vw,2.8rem);line-height:1.06;margin:1.4rem 0 .3rem;font-weight:300;
    letter-spacing:-.01em}}
  h1 span{{color:#fff}}
  .filet{{width:3.4rem;height:3px;background:#e23a3e;margin:1.1rem 0 1.6rem}}
  p.note{{color:#c3d6e6;font-size:.92rem;max-width:36rem}}
  figure.ouverture{{margin:1.6rem 0 2.4rem;text-align:center}}
  figure.ouverture img{{width:100%;max-width:26rem;height:auto;border-radius:1.1rem;
    box-shadow:0 24px 60px rgba(0,0,0,.45)}}
  figure.ouverture figcaption{{color:#8d9298;font-size:.78rem;letter-spacing:.04em;margin-top:.7rem}}
  .grille{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem}}
  .feuille{{position:relative;display:block;border-radius:.9rem;overflow:hidden;background:#0f2438;
    border:1px solid rgba(226,58,62,.35)}}
  .feuille img{{display:block;width:100%;height:auto}}
  .feuille .num{{position:absolute;top:.5rem;left:.5rem;background:#e23a3e;color:#fff;
    font-size:.7rem;font-weight:700;border-radius:999px;padding:.1rem .45rem}}
  .retour-bas{{margin-top:2.6rem}}
</style>
</head>
<body>
<div class="page">
  <a class="retour" href="../index.html">← Sailing More</a>
  <h1>La story <span>du {_date_longue(jour)}</span></h1>
  <div class="filet"></div>
  <p class="note">Les {len(feuilles)} feuilles publiées à 18 h sur Instagram et Facebook.
  La première dit ce qui a changé depuis la veille, la dernière ce qu'on suit demain.</p>
  {ouverture}
  <div class="grille">{cartes}</div>
  <p class="retour-bas"><a class="retour" href="../index.html">Retour à l'accueil</a></p>
</div>
</body>
</html>
"""


def _copier_tailles(feuilles: list[dict], jour: str) -> None:
    """Les feuilles en JPEG, **dans le dossier du soir** : `stories/<jour>/01.jpg`.

    Elles s'écrivaient à plat dans `stories/01.jpg` jusqu'au 21/11/2026 : chaque soir écrasait le
    précédent, et la page du 19/11 montrait les feuilles du 20/11. Un dossier par soir, et deux soirs
    ne peuvent plus se recouvrir.
    """
    dossier = SITE / "stories" / jour
    dossier.mkdir(parents=True, exist_ok=True)
    for f in feuilles:
        cible = dossier / f["nom"].replace(".png", ".jpg")
        if cible.exists() and cible.stat().st_mtime >= f["fichier"].stat().st_mtime:
            continue
        im = Image.open(f["fichier"]).convert("RGB")
        if im.width > 1080:
            im = im.resize((1080, int(im.height * 1080 / im.width)), Image.LANCZOS)
        im.save(cible, quality=86, optimize=True)


def _tuile(jour: str, feuilles: list[dict], eventail: Path | None) -> Path:
    """La vignette de la bande de l'accueil : l'éventail du jour, recadré sur son haut."""
    stories = SITE / "stories"
    stories.mkdir(parents=True, exist_ok=True)
    cible = stories / f"d-{jour}.jpg"
    if eventail and eventail.exists():
        # L'éventail entier, pas un recadrage : la bande d'accueil doit montrer les fiches penchées
        # et la date au centre (« je vois toujours pas les stories en éventail sur le site », 20/11).
        im = Image.open(eventail).convert("RGB")
        haut = int(im.height * 0.20)
        im = im.crop((0, haut, im.width, min(im.height, haut + int(im.width * 1.25))))
    else:
        im = Image.open(feuilles[0]["fichier"]).convert("RGB")
    im.thumbnail((420, 700), Image.LANCZOS)
    im.save(cible, quality=84, optimize=True)
    return cible


def jour_du_dernier_lot() -> str | None:
    """Le jour du dernier lot publié (le journal fait foi, pas le nom du dossier)."""
    if not JOURNAL.exists():
        return None
    jours = {jour_de(json.loads(l)["chemin"])
             for l in JOURNAL.read_text(encoding="utf-8").splitlines() if l.strip()}
    return max(jours) if jours else None


def mettre_le_jour(jour: str) -> list[Path]:
    feuilles = feuilles_du_jour(jour)
    if not feuilles:
        raise SystemExit(f"aucune feuille publiée pour le {jour} : rien à mettre sur le site")
    _copier_tailles(feuilles, jour)
    eventail = carte_du_jour(jour, feuilles)
    page = SITE / "stories" / f"{jour}.html"
    page.write_text(page_du_jour(jour, feuilles, eventail), encoding="utf-8")
    tuile = _tuile(jour, feuilles, eventail)
    return [page, *([eventail] if eventail else []), tuile]


def fichiers_a_publier(jour: str) -> list[str]:
    """Ce que l'envoi porte : la page, l'éventail, les feuilles, la tuile et l'accueil réécrit."""
    feuilles = feuilles_du_jour(jour)
    noms = [f"stories/{jour}.html"]
    if (SITE / "stories" / jour / "eventail.jpg").exists():
        noms.append(f"stories/{jour}/eventail.jpg")
    noms += [f"stories/{jour}/{f['nom'].replace('.png', '.jpg')}" for f in feuilles]
    for nom in (f"stories/d-{jour}.jpg", "index.html"):
        if (SITE / nom).exists():
            noms.append(nom)
    return noms


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jour", default="", help="AAAA-MM-JJ ; par défaut le dernier lot publié")
    ap.add_argument("--appliquer", action="store_true", help="écrire dans cache/rhum/site")
    ap.add_argument("--publier", action="store_true", help="envoyer au dépôt Pages (un commit)")
    ap.add_argument("--verifier", action="store_true", help="dire ce qui partirait, sans rien écrire")
    ap.add_argument("--ouvrir", action="store_true", help="écrire l'éventail seul, pour le regarder")
    a = ap.parse_args()
    jour = a.jour or jour_du_dernier_lot()
    if not jour:
        print("aucun lot publié dans le journal : rien à faire")
        return 0
    if a.ouvrir:
        print(carte_du_jour(jour, feuilles_du_jour(jour)) or "aucune feuille : pas d'éventail")
        return 0
    if a.verifier or not a.appliquer:
        feuilles = feuilles_du_jour(jour)
        print(f"story du {jour} · {len(feuilles)} feuille(s) : " + ", ".join(f["nom"] for f in feuilles))
        print(f"page stories/{jour}.html · éventail stories/{jour}/eventail.jpg · "
              f"tuile stories/d-{jour}.jpg · accueil réécrit")
        return 0
    ecrits = mettre_le_jour(jour)
    print("écrit : " + " · ".join(str(p.relative_to(SITE)) for p in ecrits))
    # L'accueil de la story est le **même** que celui du site : un seul écrivain (02/12/2026).
    A.accueil_2026.ecrire(A.SORTIE, A.RACINE)
    print("accueil réécrit")
    if a.publier:
        noms = fichiers_a_publier(jour)
        A.publier_en_un_seul_envoi(noms, f"site : story du {jour}")
        print(f"{len(noms)} fichier(s) en un seul envoi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
