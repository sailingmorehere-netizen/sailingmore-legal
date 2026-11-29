import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cours_page as C
for l in C.LANGUES:
    print(l, sum(len(p.split()) for p in C.TEXTES[l]["ch"]["meteo-offshore"]["p"]))
