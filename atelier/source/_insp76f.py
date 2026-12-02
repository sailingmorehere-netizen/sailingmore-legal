import re, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'projets', 'sailingmore', 'site')
for f in ('regates.html', 'equivalences.html'):
    t = open(os.path.join(S, f), encoding='utf-8').read()
    print(f, '<!--entete-debut-->' in t, 'menu-d' in t, t.count('<nav'), len(t))
    i = t.find('<body'); print(re.sub(r'\s+', ' ', t[i:i + 300]))
    b = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    print(re.findall(r'<a\s[^>]*href="(/[^"#]*|[^"#:]*\.html[^"]*)"', b)[:20])
    print(len(re.findall(r'<nav', b)), len(re.findall(r'<a ', b)))
