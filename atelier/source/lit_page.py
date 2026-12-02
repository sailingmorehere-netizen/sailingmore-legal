import re, subprocess, sys, html
u, mot = sys.argv[1], sys.argv[2]
r = subprocess.run(['curl', '-sL', '--max-time', '20', '-A', 'Mozilla/5.0', u], capture_output=True, text=True).stdout
t = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r, flags=re.S))
t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))
print(len(r), len(t))
if len(t) < 200: print(r[:300])
for m in list(re.finditer(mot, t, re.I))[:int(sys.argv[3]) if len(sys.argv) > 3 else 5]:
    print('...', t[max(0, m.start()-120):m.end()+120])
