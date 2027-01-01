from collections import Counter
from itertools import product,combinations,permutations
from anchors import gaps

def alignments(a,b):
    def lookup(x):
        seen={}
        for size in range(len(x)+1):
            for v in combinations(range(len(x)),size):
                seen.setdefault(''.join(x[i] for i in v),v)
        return seen
    A,B=map(lookup,(a,b))
    v=A.keys()&B.keys()
    top=max(map(len,v))
    for w in sorted(v):
        if len(w)==top:
            yield w,list(zip(A[w],B[w]))

def start(a,x):
    return next((i for i,(u,v) in enumerate(zip(a,x)) if u!=v),min(len(a),len(x)))

def recover(a,b,P,Q):
    assert len(P)==len(Q)
    ends=list(zip(P+[len(a)],Q+[len(b)]))
    u,v=ends[0]
    assert u==v and a[:u]==b[:v]
    path=[(i,i) for i in range(u)]
    for (i,j),(r,s) in zip(ends,ends[1:]):
        m=0
        while m<min(r-i,s-j) and a[r-m-1]==b[s-m-1]:
            m+=1
        path.extend(zip(range(r-m,r),range(s-m,s)))
    return path

def avoid(menu,v):
    i=0
    out=''
    for pair,marker in menu:
        assert i<len(v)
        out+=next(x for x in pair if v[i] not in x)+marker
        i+=v[i]==marker
    it=iter(out)
    assert not all(ch in it for ch in v)
    return out

def check(a,b,C):
    langs=[]
    for w,chain in alignments(a,b):
        C['align']+=1
        t=list(gaps(a,b,chain))
        texts={''.join(x+y for x,(p,y) in zip(v,t)) for v in product(*(dict.fromkeys(pair) for pair,y in t))}
        P,Q=[sorted({start(src,x) for x in texts if x!=src}) for src in [a,b]]
        assert recover(a,b,P,Q)==chain
        C['words']+=len(texts)
        assert C['words']<=2000000
        langs.append((w,set(P),set(Q),texts,t))
    for (u,P,Q,X,t),(v,R,S,Y,_) in permutations(langs,2):
        C['pairs']+=1
        assert C['align']+C['pairs']<=400000
        assert avoid(t,v) in X-Y
        if P<=R and Q<=S:
            if not C['substarts']:
                print('substarts',a,b,u,v,P,Q,R,S,sorted(X),sorted(Y),flush=True)
            C['substarts']+=1
        if {x for x in X if len(x)==len(a)}=={y for y in Y if len(y)==len(a)}:
            C['length_equal']+=1
            if C['length_equal']==1:
                print('length',a,b,u,v,sorted(X),sorted(Y),flush=True)
C=Counter()
for q,n in [(2,6),(3,4)]:
    sample=[''.join(v) for i in range(n+1) for v in product('abc'[:q],repeat=i)]
    for a,b in combinations(sample,2):
        check(a,b,C)
    print(q,n,C,flush=True)
