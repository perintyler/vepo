from paired682 import *
from counter672 import Count
from repair_rules import toggled
from fractions import Fraction

def book(V,g,w):
    state=simplify_units(sorted(g),w)
    if state is None:return 0,None
    fixed,rows=state
    pin={abs(t):t>0 for t in fixed}
    index=Count(V-pin.keys(),rows)
    for key,n in index.w.items():w.charge(key,n)
    if not index.root:return 0,None
    def select(i):
        x=pin|index.select(i)
        assert valid(x,g)
        return x
    return index.root[0],select

def analyze(pair,w):
    expected=pair.images()
    V=set(pair.x)
    before=pair.B|signed(pair.obs,pair.input)
    count,choose=book(V,before,w)
    assert count
    first,_=simplify_units(sorted(before),w)
    G=set(before)
    facts=[]
    for c,images in sorted(expected.items()):
        for labels_out in sorted(images,key=sorted):
            final=pair.F|signed(pair.obs,labels_out)
            fixed,_=simplify_units(sorted(final),w)
            mask=frozenset(abs(t) for t in first if -t in fixed)
            assert len(mask)<=c[2]
            facts.append((c,labels_out,mask,final))
            G.update(toggled(r,mask) for r in final)
    gap=sum(c[2]-len(mask) for c,out,mask,final in facts)
    return count,choose,G,facts,gap

def direct(a,x):
    return {c:{frozenset(labels(toggle(x,z),a.obs)) for z in masks} for c,masks in plans(x,a.F,a.D,a.K).items()}
def trial(p,j,a):
    w=Work()
    n,first,G,facts,gap=analyze(a,w)
    if gap:
        print('loose',p,j,n,gap,[(c[2],len(mask)) for c,out,mask,t in facts])
        return
    k,select=book(set(a.x),G,w)
    expected=a.images()
    for choose,size in [(first,n),(select,k)]:
        if size:
            for i in {0,size//2,size-1}:
                x=choose(i)
                assert valid(x,G)==(direct(a,x)==expected)
    print("exact",p,j,n,k,str(Fraction(k,n)),valid(a.x,G),len(facts),dict(w))
if __name__=='__main__':
    groups={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for p,j,V,B,T,D,x,r in samples():trial(p,j,Pair(x,B,B|T,D,groups[p]))
