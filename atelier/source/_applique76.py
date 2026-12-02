"""Tâche 76 : reconstruit dans la copie les pages touchées, puis passe le socle SEO dessus."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from pathlib import Path
SITE = Path(ICI).parent / 'projets' / 'sailingmore' / 'site'
import stages_page, regates_page, equivalences_page, socle_seo
print('stages', stages_page.ecrire_page(SITE))
print('regates', regates_page.ecrire_page(SITE))
print('equivalences', equivalences_page.ecrire_page(SITE))
for p in ('stages.html', 'regates.html', 'equivalences.html', 'carte.html', 'ports.html', 'lexique.html',
          'bateaux.html', 'chants-de-marin.html', 'regles-de-course.html', 'cours.html'):
    b = socle_seo.passer(racine=SITE, ecrire=True, filtre=p)
    print(p, b['vues'], b['touchees'], b['corrections'])
