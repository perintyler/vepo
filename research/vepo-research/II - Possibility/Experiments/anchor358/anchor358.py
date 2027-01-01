from collections import defaultdict,Counter
from itertools import combinations
from order_blocks import Work
def breadth(X,L):
    return len(set().union(*(L[v]for v in X)))
def eliminate(L,R,k,signs,w):
    U=set(L)
    pending=set(range(len(R)))
    inc=defaultdict(set)
    for j,row in enumerate(R):
        for x in row:inc[abs(x)].add(j)
    def largest(P,s):
        T=set(P)
        seen=set()
        queue=set().union(*(inc[v] for v in P))&pending
        while queue:
            j=queue.pop()
            c=R[j];w.charge('inspected',len(c))
            if any(x*s>0 and abs(x)in T for x in c):continue
            seen.add(j)
            for x in c:
                if abs(x)in T:
                    T.remove(abs(x))
                    queue.update((inc[abs(x)]&pending)-seen)
        return T
    steps=[]
    while U:
        w.charge('passes',1)
        buckets=defaultdict(set);pairs=set()
        for v in U:
            if len(L[v])<=k:
                buckets[tuple(sorted(L[v]))].add(v)
        count=len(U)
        def attempt(P):
            for sign in signs:
                T=largest(P&U,sign)
                if not T:continue
                assert breadth(T,L)<=k
                J=set().union(*(inc[v]for v in T))&pending
                w.charge('check',sum(len(R[j])for j in J))
                assert all(any(x*sign>0 and abs(x)in T for x in R[j])for j in J)
                pending.difference_update(J);U.difference_update(T)
                steps.append((sign,T))
        for p in sorted(buckets):
            if len(p)==1:attempt(buckets[p])
        if len(U)!=count:continue
        if k==1:break
        pairs.update(p for p in buckets if len(p)==2)
        for j in pending:
            labels={next(iter(L[abs(x)]))for x in R[j]if len(L[abs(x)])==1}
            w.charge('links',len(labels)**2)
            pairs.update(combinations(sorted(labels),2))
        for a,b in sorted(pairs):
            attempt(buckets[a,]|buckets[b,]|buckets[a,b])
        if len(U)==count:break
    return U,[R[j]for j in sorted(pending)],steps
def replay(L,R,k,steps,w):
    U=set(L)
    group={i:(j,s)for j,(s,T)in enumerate(steps)for i in T}
    for s,T in steps:
        assert T and T<=U and s in (-1,1) and breadth(T,L)<=k
        U-=T
    C=[]
    for row in R:
        w.charge("verify",len(row))
        hits=[(group[abs(i)][0],i*group[abs(i)][1]>0)for i in row if abs(i)in group]
        if hits:
            assert any(test for j,test in hits if j==min(hits)[0])
        else:C.append(row)
    return U,C
if __name__=='__main__':
    from scope356 import cases
    for key,V,C,rep,R,L,*_ in cases():
        if key not in ['global','filter']:continue
        for k,signs in [(1,(1,-1)),(2,(1,)),(2,(-1,)),(2,(1,-1))]:
            w=Work()
            try:U,Q,T=eliminate(L,R,k,signs,w)
            except OverflowError as e:
                print('skip',key,len(V),k,signs,str(e),flush=True);continue
            assert (U,Q)==replay(L,R,k,T,w)
            print('case',key,len(V),k,signs,len(U),len(Q),breadth(U,L),len(T),Counter(breadth(t,L)for s,t in T),w,flush=True)
            if k==2 and len(signs)==2:print("core",sorted(U)[:30],flush=True)
