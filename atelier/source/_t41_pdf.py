"""Tâche 41 : liens PDF de la page 609 et texte des PDF (GET seul, en mémoire)."""
import json, re, subprocess, zlib

L = json.load(open('projets/sailingmore/stages.json', encoding='utf-8'))['offres']


def get(u):
    return subprocess.run(['curl', '-sL', '-m', '25', '-A', 'Mozilla/5.0', u], capture_output=True).stdout


page = get(L[609]['lien']).decode('utf-8', 'replace')
pdfs = sorted(set(re.findall(r'href="([^"]+\.pdf)"', page)))
print(pdfs)
try:
    import io, pypdf
except ImportError:
    pypdf = None
    print('pypdf absent')
for u in pdfs:
    if pypdf:
        t = ' '.join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(get(u))).pages)
        print('\n##', u, '\n', t[:4000])
