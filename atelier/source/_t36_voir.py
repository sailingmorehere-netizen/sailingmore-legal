import sys,re
for a in sys.argv[1:]:
    i,*r=a.split(':')
    t=open(f'_t36_pages/{i}.txt').read().split('\n',1)[1]
    d,f=(int(r[0]),int(r[1])) if r else (0,2800)
    print('=====',i,t[d:f])
