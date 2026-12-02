import re, sys
for i in sys.argv[1:]:
    t = open(f'/tmp/t69/{i}.html', encoding='utf-8', errors='ignore').read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))
    print('==', i)
    for m in re.finditer(r'\d{2}/\d{2}/20\d\d|\d{1,2} (Novembre|giugno|mei|oktober)[^ ]* 20\d\d|25 mei 2026', t):
        print('  ', t[max(0, m.start() - 140):m.end() + 100])
