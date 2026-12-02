from pathlib import Path

p = Path(__file__).parent / "verifie_prix_bateaux.py"
s = p.read_text(encoding="utf-8")
a = s.index("def controle_prix")
z = s.index("def controle_comparatif")
new = '''def controle_prix(slug: str, b: dict) -> list[str]:
    """Deux prix : neuf et occasion. Chacun = entier + source, ou null (+ prix_note commune)."""
    fautes = []
    for genre in ("neuf", "occasion"):
        cle = f"prix_{genre}_eur"
        prix = b.get(cle, "absent")
        if prix == "absent":
            fautes.append(f"{cle} absent")
        elif prix is None:
            if not (b.get("prix_note") or "").strip():
                fautes.append(f"{cle} null sans prix_note")
        else:
            if not isinstance(prix, int) or isinstance(prix, bool) or prix <= 0:
                fautes.append(f"{cle} n'est pas un entier positif ({prix!r})")
            if not (b.get(f"prix_{genre}_source") or "").strip():
                fautes.append(f"prix {genre} sans source")
    if not DATE.match((b.get("prix_date") or "").strip()):
        fautes.append(f"prix_date absente ou mal formée ({b.get('prix_date')!r})")
    return fautes


'''
s = s[:a] + new + s[z:]
s = s.replace('''            prix = b.get("prix_moyen_eur")
            print(f"  {slug:22s} ✓  " + ("prix non publié" if prix is None else f"{prix} €"))''',
'''            n, o = b.get("prix_neuf_eur"), b.get("prix_occasion_eur")
            print(f"  {slug:22s} ✓  neuf {n if n else 'non publié'} · occasion {o if o else 'non publié'}")''')
s = s.replace('''    if LISTE.exists():''', '''    if not (SITE / "questionnaire-bateau.html").exists():
        return False, "questionnaire-bateau.html n'existe pas"
    if "questionnaire-bateau" not in html:
        return False, "le comparatif ne propose pas le questionnaire"
    if LISTE.exists():''', 1)
s = s.replace("(dix lignes au moins)", "(neuf lignes au moins)")
p.write_text(s, encoding="utf-8")
