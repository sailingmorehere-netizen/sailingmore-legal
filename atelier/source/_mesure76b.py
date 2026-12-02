import re, sys, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'site')
for f in sys.argv[1:]:
    t = open(os.path.join(S, f), encoding='utf-8').read()
    b = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    w = re.sub(r'<[^>]+>', ' ', b)
    print(f, 'mots', len(w.split()), 'liens', len(re.findall(r'<a\s[^>]*href="[^"]*', b)))
    for m in re.finditer(r'<script[^>]*>', t):
        end = t.find('</script>', m.start())
        print('  script', m.start(), end - m.start(), m.group(0)[:100])
