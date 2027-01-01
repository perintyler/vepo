from full718 import *
from main711 import data
from learn702 import groups,samples
def run(key,args):
    ix=Full(args)
    z=ix.z
    sizes=sorted((len({abs(t) for row in part for t in row}) for part in ix.parts),reverse=True)
    print("parts",key,len(sizes),sizes[:8])
    phase='compile'
    try:
        ix.compile()
        ix.domains()
        print("full",key,len(ix.all),ix.total,len(set().union(*(z.reachable(r) for r in ix.roots))),sorted((len(d) for d in ix.dom),reverse=True)[:8],dict(ix.w),dict(z.work))
        phase='reduce'
        r=ix.globalize(ix.constrain(set(),set()))
        print('reduced',key,z.sizes[r[0]],dict(z.work))
        phase='global'
        q=ix.globalize(ix.roots)
        assert z.sizes[q[0]]==ix.total
        print('global',key,len(z.reachable(q)),dict(z.work))
    except (OverflowError,RecursionError) as e:
        print("unknown",key,phase,str(e),dict(ix.w),dict(z.work))
if __name__=='__main__':
    for name in ['double','greedy']:run(name,data(name))
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():run((p,j),(x,B,B|T,D,ks[p]))
