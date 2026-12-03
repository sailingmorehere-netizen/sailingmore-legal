#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Photos libres des fiches importées : image de l'infobox, hébergée sur Wikimedia Commons, licence CC0 / CC-BY / CC-BY-SA.
Lectures GET seules. Rejouable (saute les fiches qui ont déjà une image) ; s'arrête après --secondes N.
Une image sans auteur ou sous une autre licence est écartée. Ne bloque jamais une fiche."""
import html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
import fiches_bateaux_import as I
import fiches_bateaux_autres as A

SITE = I.SOURCE.parent
DOSSIER = SITE / "img" / "bateaux"
UA = {"User-Agent": "generic-research-client/1.0"}
LIMITE = int(sys.argv[sys.argv.index("--secondes") + 1]) if "--secondes" in sys.argv else 420
t0 = time.time()


def lire(url):
    for essai in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as ex:
            if ex.code not in (429, 503) or essai == 2:
                raise
            time.sleep(min(int(ex.headers.get("Retry-After") or 20), 60) + 3)


def texte(v):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", v or ""))).strip()


def licence(court):
    c = court.upper().replace("-", " ")
    if c.startswith("CC0"):
        return "CC0"
    if re.fullmatch(r"CC BY SA( \d\.\d)?( [A-Z]{2})?", c):
        return "CC-BY-SA"
    if re.fullmatch(r"CC BY( \d\.\d)?( [A-Z]{2})?", c):
        return "CC-BY"
    return None


def main():
    d = json.loads(I.SOURCE.read_text(encoding="utf-8"))
    pages = {}
    for p in json.loads(I.CACHE.read_text(encoding="utf-8")):
        pages["https://en.wikipedia.org/w/index.php?title=" + urllib.parse.quote(p["titre"].replace(" ", "_"))] = p
    autres = {}
    for lg in A.GABARIT:
        for p in json.loads((A.CACHE / f"{lg}.json").read_text(encoding="utf-8")):
            autres[f"https://{lg}.wikipedia.org/w/index.php?title=" + urllib.parse.quote(p["titre"].replace(" ", "_"))] = p
    vus_f = I.CACHE.parent / "images-vues.json"
    vus = set(json.loads(vus_f.read_text())) if vus_f.exists() else set()
    voulu = {}
    ordre = lambda b: (b.get("origine") != A.ORIGINE, not b["constructeur"].startswith(("Bénéteau", "Jeanneau", "Dufour", "Bavaria", "Hanse", "Elan", "X-Yachts", "Dehler")), b["nom"])
    for b in sorted(d["bateaux"], key=ordre):
        if b.get("origine") not in ("wikipedia-en", A.ORIGINE) or b.get("images") or b["slug"] in vus:
            continue
        url = b["sources"][0]["url"].split("&oldid=")[0]
        if b["origine"] == A.ORIGINE:      # photos JPEG seulement : les PNG de ces encadrés sont souvent des plans de voilure
            lg, p = url[8:10], autres.get(url)
            ib = A.infobox(p["texte"], lg) if p else {}
            v = next((ib[k] for k in ("bild", "foto", "immagine", "billede") if k in ib), "")
            m = re.search(r"([^\[\]|=:{}]+\.jpe?g)", v, re.I)
        else:
            p = pages.get(url)
            v = I.infobox(p["texte"]).get("image", "") if p else ""
            m = re.search(r"([^\[\]|=:{}]+\.(?:jpe?g|png))", v, re.I)
        if m:
            voulu[b["slug"]] = (b, "File:" + m.group(1).strip().replace("_", " "))
    print(len(voulu), "fiches avec une image d'infobox à examiner", flush=True)
    DOSSIER.mkdir(parents=True, exist_ok=True)
    liste, pris, echecs = list(voulu.values()), 0, 0
    for i in range(0, len(liste), 25):
        if time.time() - t0 > LIMITE or echecs >= 3:
            break
        lot = liste[i:i + 25]
        q = urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, "prop": "imageinfo",
                                    "iiprop": "url|extmetadata|timestamp", "iiurlwidth": 500, "titles": "|".join(t for _, t in lot)})
        rep = json.loads(lire("https://commons.wikimedia.org/w/api.php?" + q))["query"]
        alias = {n["from"]: n["to"] for n in rep.get("normalized", [])}
        infos = {p["title"]: p["imageinfo"][0] for p in rep["pages"] if p.get("imageinfo")}
        for b, t in lot:
            if time.time() - t0 > LIMITE or echecs >= 3:
                break
            info = infos.get(alias.get(t, t))
            meta = (info or {}).get("extmetadata", {})
            court = texte(meta.get("LicenseShortName", {}).get("value"))
            auteur = texte(meta.get("Artist", {}).get("value"))
            lic = licence(court)
            if not (info and lic and auteur and len(auteur) <= 120 and info.get("thumburl")):
                vus.add(b["slug"])
                continue
            ext = ".png" if info["thumburl"].lower().split("?")[0].endswith(".png") else ".jpg"
            try:
                octets = lire(info["thumburl"])
            except urllib.error.HTTPError as ex:
                print("image non reçue", ex.code, b["slug"], flush=True)
                echecs += 1
                continue
            echecs = 0
            if len(octets) > 450_000 or not (octets[:3] == b"\xff\xd8\xff" or octets[:8] == b"\x89PNG\r\n\x1a\n"):
                vus.add(b["slug"])
                continue
            (DOSSIER / (b["slug"] + ext)).write_bytes(octets)
            date = texte(meta.get("DateTimeOriginal", {}).get("value"))
            if not re.match(r"\d{4}-\d\d-\d\d", date):
                date = info.get("timestamp", "")
            b["images"] = [{"fichier": f"img/bateaux/{b['slug']}{ext}", "auteur": auteur, "licence": lic, "licence_detail": court,
                            "licence_url": meta.get("LicenseUrl", {}).get("value", ""), "url_source": info["descriptionurl"],
                            "date": date[:10]}]
            pris += 1
            time.sleep(1.2)
        I.SOURCE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        vus_f.write_text(json.dumps(sorted(vus)))
    print(pris, "images ajoutées ; arrêt sur échecs" if echecs >= 3 else "images ajoutées")


if __name__ == "__main__":
    main()
