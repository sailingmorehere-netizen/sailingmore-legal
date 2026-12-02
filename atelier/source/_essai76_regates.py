import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
import regates_page
out = Path(os.path.dirname(os.path.abspath(__file__))) / '..' / '_essai76'
out.mkdir(exist_ok=True)
print(regates_page.ecrire_page(out))
t = (out / 'regates.html').read_text(encoding='utf-8')
b = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
print(len(t), len(re.sub(r'<[^>]+>', ' ', b).split()))
