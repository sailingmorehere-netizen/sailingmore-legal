import re,html,urllib.request,json
h=urllib.request.urlopen(urllib.request.Request('https://www.laboratorionautico.it/corso-regata-2026-2027/',headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read().decode('utf8','replace')
t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',h))))
i=t.find('Giornata 1')
print(t[max(0,i-900):i+1800])
d=json.load(open('projets/sailingmore/stages.json'))
for k in (520,547,938,939,940):
    print(k,d['offres'][k])
