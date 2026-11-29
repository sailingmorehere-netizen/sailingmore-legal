import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import cours_page as C
for l in C.LANGUES:
    print(l, len(" ".join(C.TEXTES[l]["ch"]["meteo-lac"]["p"]).split()))
