from trace873 import *
from nearest_reduce import elimination_order
from unittest.mock import patch
from itertools import product
import sys
E=Path(__file__).parent

def design(delay,sign,r):
    def order(rows,visible,expand,w,default):
        r.setdefault('build',[]).append(w)
        if sign>0:return elimination_order(rows,visible,expand,w,delay)
        top=max(map(abs,expand.values()),default=0)+1
        def flip(i):return top-i if i>0 else -top-i
        return list(map(flip,elimination_order([tuple(map(flip,c)) for c in rows],
                        set(map(flip,visible)),{i:flip(j) for i,j in expand.items()},w,delay)))
    return patch('effect_spectrum.elimination_order',order)

def check(d,s):
    x=dict.fromkeys(range(1,7),False)
    y=dict.fromkeys(x,True)
    K=[(0,q,1) for q in ((1,2),(-2,3),(1,),(4,),(1,2),(5,),(-4,),(2,))]
    H={(-1,4),(-2,3,4),(-4,5,6)}
    obs={j:q for j,(_,q,_) in enumerate(K)}
    def image(z):return tuple(j in labels(z,obs) for j in obs)
    grid=[dict(zip(x,t)) for t in product([True,False],repeat=6)]
    good={image(z) for z in grid if valid(z,H) and 2<=sum(z.values())<=4}
    for rank,expected in enumerate(sorted(good)):
        out={}
        with design(d,s,out):mid=select(x,y,H,K,2,4,rank,out)
        assert image(mid)==expected and out['volume']==len(good)
    return len(good)

def run(delay,sign):
    old=next(r for r in map(json.loads,(E.parent/'trace873/main.log').read_text().splitlines()) if r['key']==143)
    r=dict(delay=delay,sign=sign,test=check(delay,sign))
    row,route,K,w=next(t for t in panel() if t[0]['key']==143)
    A,C=route.start,route.end
    d=sum(A[i]!=C[i] for i in A)
    r.update(work=w,distance=d,peak=route.cap)
    try:
        with design(delay,sign,r):mid=select(A,C,route.rows,K,d//2,(d+1)//2,None,r)
        assert mid is not None
        steps,split=route.expand(mid,w)
        r.update(steps=steps,split=split,selected=sorted(i for i in mid if mid[i]))
    except OverflowError as exc:r['unknown']=str(exc)
    if 'volume' in r:assert r['volume']==old['volume']
    return r
if __name__=='__main__':print(json.dumps(run(*map(int,sys.argv[1:])),sort_keys=True))
