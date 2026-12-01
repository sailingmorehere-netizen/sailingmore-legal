import re,json,sys,glob
sys.path.insert(0,'scripts')
import lieux_stages63 as L
d=json.load(open('projets/sailingmore/stages.json'))['offres']
K=re.compile(r"\b(based (?:in|at|out of)|depart\w*|embarkation|embark\w*|base\b|marina|meet(?:ing)? (?:in|at|point)|take[s]? place|located|location|au départ|départ de|port de|rendez-vous|Road Town|Hodges|Nanny Cay|Tortola|BVI|Lefkas|Lefkada|Athens|Alimos|Lavrion|Vounaki|Corfu|Kos\b|Skiathos|Croatia|Split|Trogir|Arzal|Arradon|Vannes|Lorient|Saint-\w+|La Rochelle|Marseille|Toulon|Hyères|Brest|Gruissan|Sète|Camargue|Granville|Cherbourg|Açores|Horta|Madère|Canaries)",re.I)
for i in map(int,sys.argv[1:]):
    o=d[i];t=open(f'_t36_pages/{i}.txt').read().split('\n',1)[1]
    print('=====',i,o['ecole'],'|',o['titre'],len(t))
    fin=0;n=0
    for m in K.finditer(t):
        if m.start()<fin: continue
        a=max(0,m.start()-90);fin=m.end()+130;print('  -',t[a:fin]);n+=1
        if n>=int(__import__('os').environ.get('N','8')):break
