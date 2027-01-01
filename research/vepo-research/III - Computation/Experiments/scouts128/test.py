def scout(rows,p,k,ask):
    first=max(range(p),key=lambda j:sum(j in s for s in rows))
    outcome=ask(first,list(range(len(rows))))
    A=[i for i,v in enumerate(outcome) if v>=0]
    if not A:return
    donors={j:[i for i in A if j in rows[i]] for j in range(p) if j!=first}
    for j in sorted(donors,key=lambda j:-len(donors[j])):
        ids=donors[j] or [A[0]]
        if k and len(ids)>1:
            if ask(j,ids[:1])==[1]:
                ask(j,ids[1:])
                k-=1
        else:
            ask(j,ids)
from itertools import combinations_with_replacement as multisets
from collections import Counter
import sys
print(sys.version)
ct=Counter()
def test(rows,p,a,h,k):
    n=len(rows)
    A={i for i in range(n) if a>>i&1}
    H={j for j in range(p) if h>>j&1}
    E={(i,j) for i in A for j in rows[i]&H}
    r=len({i for i,j in E})
    c=len({j for i,j in E})
    f,g=len(A)-r,p-c
    opt=n-len(A)+len(E)+max(f,g) if A else n
    tape=[]
    calls=[]
    def ask(j,idx):
        assert idx
        calls.append((j,idx))
        tape.extend((i,j) for i in idx)
        return [int(j in H) if i in A else -1 for i in idx]
    scout(rows,p,k,ask)
    assert len(calls)<=p+k and E<=set(tape) and len(set(tape))==len(tape)
    assert {i for i,j in tape}==set(range(n))
    if A:assert {j for i,j in tape if i in A}==set(range(p))
    excess=len(tape)-opt
    bound=min(n*(p-1),(p-k)*(n-1))
    assert 0<=excess<=bound
    den=max(n,p+k*(n-1))
    assert excess*den<=n*p*opt
    if not k or p*(p-1-k)>=k*(n-1):assert len(tape)*den<=n*p*opt
    ct['cases']+=1
    ct['full']+=n*p
    ct['scout']+=len(tape)
    ct['cert']+=opt
    ct['calls']+=len(calls)
    ct['nonzero_tight']+=excess==bound>0
    assert ct['cases']<=550000
for p,N in [(1,6),(2,6),(3,4),(4,2)]:
    for n in range(1,N+1):
        for masks in multisets(range(1<<p),n):
            rows=[{j for j in range(p) if m>>j&1} for m in masks]
            for a in range(1<<n):
                for h in range(1<<p):
                    for k in range(p):
                        test(rows,p,a,h,k)
    print(p,ct,flush=True)

