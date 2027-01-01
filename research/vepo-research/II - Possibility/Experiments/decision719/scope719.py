from circuit719 import *
from main711 import data
from learn702 import groups,samples

def cases():
    for name in ["double","greedy"]:yield name,data(name)
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():yield (p,j),(x,B,B|T,D,ks[p])

def run(key,args,cls=Circuit):
    results=set()
    for policy in [1,0]:
        a=cls(args,policy)
        try:
            a.compile()
            t=a.query()
            assert t and t[2]==a.low[a.root]
            results.add(t)
            print('ok',policy,key,a.dom[a.root].bit_count(),*t,dict(a.w))
        except (OverflowError,RecursionError) as e:
            print('unknown',policy,key,str(e),dict(a.w))
    assert len(results)<=1
if __name__=='__main__':
    for key,args in cases():run(key,args)
