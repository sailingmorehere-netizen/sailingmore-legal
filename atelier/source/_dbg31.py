import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accueil_site as a
p = a.fichiers_a_publier()
print(len(p), [x for x in p if 'pavillons-et' in x or 'lettre-par' in x])
print(sorted(x.name for x in a.SITE.glob('cours-*.html') if 'pavillons-et' in x.name))
