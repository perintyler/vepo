from ladder853 import *
from closure855 import verify
from effect_spectrum import EffectSpectrum
from factored_spectrum import FactoredSpectrum
from repair_rules import TRUE,holds
E=Path(__file__).parent

def project(A,C,H,steps,w):
    order={i:j for j,g in enumerate(steps) for i in g}
    assert set(order)=={i for i in A if A[i]!=C[i]}
    pins={(i if A[i] else -i,) for i in A if i not in order}
    arcs=set()
    for c in H:
        w.charge('incidence',len(c),2000000)
        if any(abs(i) not in order and holds(A,i) for i in c):continue
        new={order[abs(i)] for i in c if abs(i) in order and holds(C,i)}
        old={order[abs(i)] for i in c if abs(i) in order and holds(A,i)}
        if new&old:continue
        w.charge('choose',len(new)*len(old))
        _,a,b=min((j-i,i,j) for i in new for j in old if i<j)
        arcs.add((a,b))
    def end(i):return i if C[i] else -i
    ideal=set(pins)
    for g in steps:
        t=end(g[0])
        for i in g[1:]:
            ideal.update([(t,-end(i)),(-t,end(i))])
    for i,j in arcs:ideal.add((end(steps[i][0]),-end(steps[j][0])))
    return ideal,pins|set(H),arcs

def pair(A,C,H,steps,w,r):
    ideal,static,arcs=project(A,C,H,steps,w)
    r.update(arcs=sorted(arcs),weights=list(map(len,steps)))
    order=sorted(A)
    chunks=[(0,(i,),1) for i in order]
    for key,rows in [('static',static),('ideal',ideal)]:
        z=FactoredSpectrum(A,set(),rows,{},chunks)
        r[key]=z.counts
        r[key+'work']=[z.work,z.arithmetic]
    assert all(r['static'].get(k,0)>=v for k,v in r['ideal'].items())
    ix=EffectSpectrum(A,set(),ideal,{},chunks)
    assert ix.counts==r['ideal']
    r['address']=ix.work
    d=sum(map(len,steps))
    m=min(ix.counts,key=lambda i:(max(i,d-i),i))
    rank=ix.counts[m]//2
    changes=ix.select(m,rank,w)
    assert ix.address(changes,w)==(m,rank)
    delta={order[j] for j in changes}
    assert len(delta)==m and valid(toggle(A,delta),ideal) and valid(toggle(A,delta),H)
    left=[g for g in steps if g[0] in delta]
    right=[g for g in steps if g[0] not in delta]
    assert {i for g in left for i in g}==delta
    verify(A,C,H,left+right,w)
    r.update(mid=m,rank=rank,selected=sorted(delta),split=len(left),path=left+right)

def inputs():
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'closure855/main.log').read_text().splitlines())}
    for k,tag,x,y,obs,H,d,A,L,C in records():
        p=prior[k,tag]
        steps=p['direct']['steps']
        assert max(map(len,steps))==p['bound']
        yield k,tag,A,C,H,steps

if __name__=='__main__':
    for k,tag,A,C,H,steps in inputs():
        w=Budget()
        r=dict(key=k,tag=tag,work=w,d=sum(map(len,steps)))
        try:pair(A,C,H,steps,w,r)
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
