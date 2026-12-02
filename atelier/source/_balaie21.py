import json,re,html,collections,urllib.request,concurrent.futures as cf
d=json.load(open('projets/sailingmore/stages.json'))
m=[o for o in d['offres'] if not o.get('debut') and not o.get('hors_offre')]
n=collections.Counter(o['lien'] for o in m if o.get('lien'))
M=r'(?:jan|f[eé]v|feb|mar|m[aä]r|apr|avr|abr|may|mai|mag|jun|juin|giu|jul|juil|lug|aug|ao[uû]t|ago|sep|set|oct|okt|ott|nov|dec|d[eé]c|dez|dic|maa|mei)[a-zéûä]*'
R=re.compile(r'(?:\b\d{1,2}[./]\d{1,2}[./]2027\b|\b2027-\d\d-\d\d\b|\b\d{1,2}(?:st|nd|rd|th|\.)?\s+(?:de\s+)?'+M+r'\.?\s+(?:de\s+)?2027\b|\b'+M+r'\.? \d{1,2}(?:st|nd|rd|th)?,? 2027\b)',re.I)
def f(l):
    try:
        r=urllib.request.urlopen(urllib.request.Request(l,headers={'User-Agent':'Mozilla/5.0'}),timeout=20)
        h=r.read(3000000).decode('utf8','replace')
    except Exception as e:
        return l,str(e)[:30],[]
    t=re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',h)
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
    return l,'ok',[t[max(0,x.start()-70):x.end()+40] for x in R.finditer(t)]
res=list(cf.ThreadPoolExecutor(12).map(f,n))
print(len(n),'liens',collections.Counter(s for _,s,_ in res).most_common(6))
h=[(n[l],l,x) for l,s,x in res if x]
print(len(h),'liens avec date 2027 ;',sum(a for a,_,_ in h),'offres')
for a,l,x in sorted(h,reverse=True):
    print(a,l,len(x),'|',' || '.join(x[:2]))
