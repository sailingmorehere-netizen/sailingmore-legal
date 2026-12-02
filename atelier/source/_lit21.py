import json,re,html,urllib.request
d=json.load(open('projets/sailingmore/stages.json'))
for cle in ('laboratorionautico.it/corso-regata','Jugendsegelkurs','Segelkurs-See-SSS','kapsejladsskolen'):
    c=[(i,o) for i,o in enumerate(d['offres']) if cle in (o.get('lien') or '')]
    for i,o in c:
        print(i,o['titre'],o.get('debut'),o.get('fin'),o.get('hors_offre'),o['lien'])
    h=urllib.request.urlopen(urllib.request.Request(c[0][1]['lien'],headers={'User-Agent':'Mozilla/5.0'}),timeout=25).read().decode('utf8','replace')
    h=re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',h)
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h)))
    x=[m.start() for m in re.finditer('2027',t)]
    print(t[max(0,x[0]-900):x[-1]+300][:2200] if cle!='Segelkurs-See-SSS' else t[x[0]-500:x[0]+200])
    print('-----')
