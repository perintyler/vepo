from pin676 import *
from math import comb
def minimal(H,w):
    current=[frozenset()]
    for q in sorted(H,key=lambda r:(len(r),tuple(map(sorted,r)))):
        w.charge("product",len(current)*len(q),200000)
        batch={s|t for s in current for t in q}
        w.charge("cells",sum(map(len,batch)),2000000)
        current=simplify(batch,w)
        if len(current)>20000:raise OverflowError("unions")
    return current
def allsets(a,H,w):
    ok=set()
    while True:
        added=[]
        for r in minimal(H,w):
            if r in ok:continue
            S=a.must|r
            bad=a.bad(S)
            if not bad:ok.add(r)
            for m in bad:added.append(a.cut(m,S))
        if not added:return simplify(ok,w),H
        for q in added:
            if q not in H:H.append(q)
def classify(a,doc):
    a.must=pin(a,doc)
    S,H,w=a.optimum()
    M,H=allsets(a,H,w)
    assert len(S)==len(a.must)+min(map(len,M))
    return M,H,w
def greedy_found():
    return set(json.loads(Path(__file__).with_name("pin.log").read_text().splitlines()[0].split(' ',2)[2].split(' {')[0]))
if __name__=='__main__':
    a,B=anchor()
    M,H,w=classify(a,greedy_found())
    U=set().union(*M)
    assert len(U)<=16
    hist=Counter()
    for b in product([0,1],repeat=len(U)):
        S={i for i,on in zip(sorted(U),b) if on}
        pred=any(s<=S for s in M)
        assert pred==all(any(t<=S for t in q) for q in H)
        if pred:hist[len(S)]+=1
    print('all',len(a.must),len(H),len(M),sorted(U),sorted(hist.items()),len(a.x)-len(a.must)-len(U))
    print('w',dict(a.w),dict(w))
    for s in M:print('choice',sorted(s))
