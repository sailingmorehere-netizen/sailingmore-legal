#!/usr/bin/env python3
# © 2026 Sailing More — tous droits réservés. All rights reserved.
"""Les pages du cours sont-elles dans fichiers_a_publier() ? Sortie 0 si oui (19 pages x 6 langues + sommaires)."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accueil_site

publie = set(accueil_site.fichiers_a_publier())
SITE = accueil_site.SITE
construites = {p.name for p in SITE.glob('cours-*.html')} | {'cours.html'}
mal = sorted(construites - publie)
for n in ('cours.html', 'cours-le-bateau-et-son-vocabulaire.html', 'cours-revision.html', 'cours-le-vent-et-les-allures.html',
          'cours-en.html', 'cours-le-bateau-et-son-vocabulaire-en.html', 'cours-le-bateau-et-son-vocabulaire-de.html',
          'cours-le-bateau-et-son-vocabulaire-es.html', 'cours-les-pavillons-de-course.html'):
    if n not in publie:
        mal.append(n)
chap = [n for n in construites if re.match(r'cours-.+\.html$', n)]
print('cours : %d fichiers construits, %d non publiés' % (len(construites), len(mal)))
if len(construites) < 19 * 6 or mal:
    print('manque :', mal[:10])
    raise SystemExit(1)
