import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bateaux_dessins as bd
c = bd.cotes_reelles()
print(len(c), "bateaux :", sorted(c)[:9])
