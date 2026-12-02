import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import accueil_site as A
print(ICI, A.SITE, getattr(A, 'RACINE', None), getattr(A, 'ICI', None))
import stages_page, regates_page, socle_seo
print(stages_page.SITE, socle_seo.SITE)
for p in (A.SITE / 'regates.html', os.path.join(ICI, '..', 'projets', 'sailingmore', 'site', 'regates.html')):
    print(p, os.path.getsize(p), os.path.getmtime(p))
