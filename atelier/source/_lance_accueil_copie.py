"""Lance accueil_site.py DANS la copie de travail (SITE_ROOT = la copie)."""
import os, sys, runpy
from pathlib import Path
racine = Path(__file__).resolve().parent.parent
os.environ["SITE_ROOT"] = str(racine)
os.environ["SAILINGMORE_RACINE"] = str(racine)
sys.path.insert(0, str(racine / "scripts"))
sys.argv = ["accueil_site"] + sys.argv[1:]
runpy.run_path(str(racine / "scripts" / "accueil_site.py"), run_name="__main__")
