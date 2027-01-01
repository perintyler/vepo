from main713 import *
from factor714 import factor,copy,EMPTY
def components(f):
    z,v=f.blockers()
    if z.sizes[v[0]]>512:raise OverflowError('core expansion')
    parts=[]
    for k in range(z.sizes[v[0]]):
        row,_=z.select(v,k)
        new=[p for p in parts if p.isdisjoint(row)]
        new.append(frozenset().union(row,*(p for p in parts if not p.isdisjoint(row))))
        parts=new
    return frozenset(parts)

def fees(z,v,w):
    # minimum physical fee minus size, histogram
    data={0:Counter(),1:Counter({0:1})}
    for n in sorted(z.reachable(v)):
        i,l,h=z.nodes[n]
        d=Counter()
        for (child,c),k in [(l,0),(h,1)]:
            for t,u in data[child].items():d[t+c-k]+=u
        w.charge('hist',len(d),2000000)
        data[n]=d
    return {k+v[1]:n for k,n in sorted(data[v[0]].items())}
def report(case,args):
    family=EffectFamily(*args)
    blocks=components(Fail(family))
    w=Work()
    result=[]
    sets=[]
    for mode in ['fee','flat','minimal']:
        z,v=copy(family.diagram,family.root,mode!='fee')
        if mode=='minimal':v=z._apply('reduce',v,EMPTY,0)
        factors=factor(z,v,w)
        parts=frozenset(frozenset(z.nodes[i][0] for i in z.reachable((n,0))) for n in factors)
        sets.append(parts)
        sizes=dict(sorted(Counter(z.sizes[n] for n in factors).items()))
        result.append((z.sizes[v[0]],len(parts),sizes,max(map(len,parts)),sum(z.sizes[n] for n in factors)))
        if mode=='minimal':assert parts==blocks
        if mode=='fee' and case in ['double','greedy']:
            print("work",case,dict(w),dict(z.work),fees(z,v,w))
            print("parts",case,sorted((sorted(p) for p in parts if len(p)>2)))
    print('case',case,result,sets[0]==sets[1],sets[1]==sets[2])
if __name__=='__main__':
    for name in ['double','greedy']:report(name,data(name))
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():report((p,j),(x,B,B|T,D,ks[p]))
