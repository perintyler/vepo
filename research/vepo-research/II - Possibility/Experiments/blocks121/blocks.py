from endpoint import *
from graphs import loadgraph,history
import json,sys
from pathlib import Path
from math import factorial,log10
from itertools import accumulate
from operator import or_
base=Path(__file__).resolve().parent.parent
cases=tags+list(history)
def get(tag):
    if tag in tags:
        f=Family(tag)
        p,c=json.loads((base/'schedule115'/(tag+'best.json')).read_bytes())
    else:
        f=Family(fixture=loadgraph(tag))
        r=json.loads((base/'peel119'/(tag+'plan.json')).read_bytes())
        p=list(accumulate((1<<i for i in r['order']),or_,initial=0))
        c=r['misses']
    assert list(map(f.cost,p))==c and p[-1]==f.U and not p[0]
    return f,p,max(c)
def possible(a,b):
    m=a|b
    return bool(a and b and m&(m-1))
def charge(w,n):
    w['scans']+=n
    if w['scans']>20000000:raise OverflowError('scans')
def static(f,L,x,z,w):
    w['calls']+=1
    charge(w,len(f.a))
    return sum(possible(a&z,b&~x) for a,b in zip(f.a,f.b))<=L
def gaps(f,p,L,safe,w):
    lim=[]
    j=0
    for i in range(f.n):
        j=max(j,i+1)
        while j<f.n and safe(f,L,p[i],p[j+1],w):j+=1
        assert j>i
        lim.append(j)
    return lim
def optimum(lim,w):
    n=len(lim)
    best=[(1,1,())]+[None]*n
    for i,b in enumerate(lim):
        size,count,blocks=best[i]
        for j in range(i+1,b+1):
            w['steps']+=1
            assert w['steps']<=2000000
            v=size*factorial(j-i)
            if best[j] is None or v>best[j][0]:best[j]=v,count,blocks+(j-i,)
            elif v==best[j][0]:best[j]=v,best[j][1]+count,best[j][2]
    return best[-1]
def run(tag,safe,folder):
    f,p,L=get(tag)
    w=Counter()
    try:
        lim=gaps(f,p,L,safe,w)
        v,c,b=optimum(lim,w)
    except OverflowError as e:
        print(tag,'cap',e,w,flush=True)
        return
    print(tag,L,round(log10(v),3),c,b,w,flush=True)
    Path(folder,tag+safe.__name__+'.json').write_text(json.dumps([lim,v,c,b]))
if __name__=='__main__':
    for tag in cases:run(tag,static,sys.argv[1])
