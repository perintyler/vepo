"""Anonymous sets of distinct missing identities suffice. Repeat rows add no work."""
from itertools import combinations
from math import comb

def subsets(a):
    for k in range(len(a)+1):
        yield from combinations(a,k)

def play(n,t):
    A=tuple(range(n-6))
    B=tuple(range(n-6,n))
    assert n in (11,12) and t in (7,8)
    pairs=[i for i in range(16) if i.bit_count()==2]
    triples=[i for i in range(16) if i.bit_count()==3 and i&1]
    scripts={}
    cases=checks=0
    for lost in subsets(tuple(range(n))):
        if len(lost)>t: continue
        cases+=1
        unseen={x:(1<<n)-1-(1<<x) for x in lost}
        unseen[-1]=(1<<n)-1
        seen=set()
        history=[]
        def ask(q):
            nonlocal checks
            key=tuple(history)
            assert scripts.setdefault(key,q)==q
            failed=tuple(x for x in lost if q>>x&1)
            history.append((q,failed))
            seen.update(failed)
            for x in unseen:
                checks+=1
                if x not in failed: unseen[x]&=~q
        ask((1<<len(A))-1)
        first=sorted(seen)
        codes=[15]*n
        def query(j):
            return sum(1<<x for x,c in enumerate(codes) if c>>j&1)
        if len(first)<=4:
            for i,x in enumerate(first): codes[x]=1<<i
            for x,c in zip(B,pairs): codes[x]=c
            ask(query(0))
        else:
            for x,c in zip(first,pairs): codes[x]=c
            ask(query(0))
            second=sorted(seen-set(A))
            assert len(second)<=len(triples)
            for x,c in zip(second,triples): codes[x]=c
            assert query(0)==history[1][0]
        for j in range(1,4): ask(query(j))
        assert seen==set(lost) and all(z==0 for z in unseen.values())
    print(n,t,cases,checks,len(scripts))
    return checks

if __name__=='__main__':
    total=sum(play(n,t) for n in (11,12) for t in (7,8))
    print('row query checks',total)
    assert total<2000000
    for r in range(2,33):
        c=comb(2*r,r)
        l=comb(2*r,r-1)
        end=l+1+c//2
        assert c+1<=end and c+l==comb(2*r+1,r)<2*c
        assert comb(2*r-1,r)==c//2
        if r in (2,3,4,16,32):
            print('q targets fixed adaptive',2*r+1,(c+1,end),c+l,2*c)
