from itertools import product,combinations
from collections import Counter
from math import comb
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent/'unit39'))
from cluster import layout

stats=Counter()
def subsets(a):
    for k in range(len(a)+1):
        yield from combinations(a,k)

def encode(P,marks):
    assert all(x>0 and x-1 not in marks for x in marks)
    m=[('00','10') if i+1 in marks else ('0','1') for i in range(P) if i not in marks]
    assert sum(len(x) for x,y in m)==P
    return m

def shifted(R,P,marks,A,H,decode):
    middle=encode(P,marks)
    D=len(marks)
    assert P+3*R<1000000
    stats['longest']=max(stats['longest'],P+3*R)
    stats['middle_sites']+=len(middle)
    # Generate fixed zeros from actual menu alternatives.
    arr=[i for i,(x,y) in enumerate(zip(''.join(x for x,y in middle),''.join(y for x,y in middle))) if x==y]
    assert set(arr)==marks
    mask=sum(1<<i for i in arr)
    counts=Counter()
    z=0
    for S in subsets(range(R+1)):
        if not S: continue
        stats['shifts']+=1
        assert stats['shifts']<=100000
        k=len(S)
        span=S[-1]-S[0]
        forced=0
        for i in S:
            forced|=(mask<<i)|((1<<i)-1)|(((1<<(R-i))-1)<<(i+P))
        free=P+R-forced.bit_count()
        e=sum(y-x in A for x,y in combinations(S,2))
        assert free==P-span-k*D+H*e
        counts[k,e]+=1<<(R-span)
        z+=(1 if k%2 else -1)<<free
    if decode:
        b=1<<H
        q=P-R-(R+1)*D
        assert q>=0 and (z>>q)<<q==z
        v=z>>q
        for k in range(R+1,0,-1):
            for e in range(comb(R+1,2)+1):
                sign=1 if k%2 else -1
                c=(sign*v)%b
                assert c==counts[k,e]<b//2
                v=(v-sign*c)>>H
        assert v==0
        stats['decoded']+=1
    else:
        pad=[('0','00')]*R
        words=set()
        for parts in product(*(pad+middle+pad)):
            stats['vectors']+=1
            assert stats['vectors']<=200000
            w=''.join(parts)
            if len(w)==P+3*R: words.add(w)
        assert len(words)==z
        print('literal',R,P,sorted(marks),len(words))
for R in (1,2,3):
    for d in [0,*range(2,R+1)]:
        marks={R} if d==0 else {R,R+d}
        shifted(R,2*R+d+1,marks,{d} if d else set(),1,False)
for R in range(1,7):
    for A in subsets(range(2,R+1)):
        H=2*R+2
        D=H*(comb(R+1,2)+1)
        pos=R+1
        marks=set()
        for d in A:
            for i in range(H):
                marks.update((pos,pos+d))
                pos+=d+R+1
        while len(marks)<D:
            marks.add(pos)
            pos+=R+1
        assert len(marks)==D
        P=max(pos+R,(R+1)*D+R)
        shifted(R,P,marks,set(A),H,True)
print(dict(stats))
for n in range(1,6):
    for g in subsets(list(combinations(range(n),2))):
        R,h,A=layout(n,set(g))
        v=sorted(x for x in A if R-x in A)
        b=Counter()
        for T in subsets(v):
            stats['graph_subsets']+=1
            assert stats['graph_subsets']<=3000000
            if all(y-x in A for x,y in combinations(T,2)):
                b[len(T)]+=1
        a=Counter()
        for S in subsets(range(n)):
            stats['graph_subsets']+=1
            if all(x not in S or y not in S for x,y in g):
                a[len(S)]+=1
        assert b[0]==a[0]==1 and max(b.values())<1<<h
        assert all(b[k]==2*a[k] for k in range(1,2*n+1))
        stats['graphs']+=1
print(dict(stats))
