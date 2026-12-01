"""Tâche 35 : la tête de stages.html reconstruite contre celle en ligne."""
import re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
for nom, p in (('ligne', R / '_essai35_controle/live-stages.html'), ('copie', R / 'cache/rhum/site/stages.html')):
    h = p.read_text(encoding='utf-8')
    print(nom, len(h.encode()), 'o | title', re.findall(r'<title>(.*?)</title>', h)[:1])
    for m in (r'name="description"', r'rel="canonical"', r'hreflang=', r'property="og:', r'application/ld\+json',
              r'class="entete', r'stages-proches\.js', r'<h1'):
        print('   ', m, len(re.findall(m, h)))
    print('    description', re.findall(r'name="description" content="([^"]*)"', h)[:1])
