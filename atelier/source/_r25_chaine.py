import sys, shutil, tempfile, re, collections
from pathlib import Path
sys.path.insert(0, 'scripts')
import socle_seo, sitemap_site
with tempfile.TemporaryDirectory(dir='.') as tmp:
    d = Path(tmp) / 'site'
    shutil.copytree('projets/sailingmore/site', d)  # copy2 par défaut : les dates de fichier suivent
    for tour in (1, 2):
        b = socle_seo.passer(d)
        print('tour', tour, 'vues', b['vues'], 'touchées', b['touchees'], 'dates bougées', b['dates_bougees'])
    print('sitemap', sitemap_site.fusionner(d), 'ports', sitemap_site.fusionner_ports(d))
    x = (d / 'sitemap.xml').read_text()
    print(collections.Counter(re.findall(r'<lastmod>(.*?)<', x)).most_common(5))
    print('mémoire', (d / 'dates-modif.json').stat().st_size, 'octets')
