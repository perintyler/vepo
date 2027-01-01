from dom648 import *
for p,V,F,G,D,chunks in data():
    K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
    for a in ['probes','refine','bonus']:
        w=Work()
        try:
            plan=compile_all(F,G,D,K,w,**{a:False})
            print(p,a,'cert',len(plan),sum(map(len,plan.values())),w['scan'])
        except (Unknown,OverflowError) as e:print(p,a,'unknown',str(e)[:190],w['scan'])
