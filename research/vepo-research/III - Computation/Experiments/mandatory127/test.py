def schedule(rows,p,ask):
    # ask returns -1 disabled, 0 active missing leaf, 1 active healthy.
    # Every observation on a live sensitive edge also supplies its private payload.
    U=set(range(len(rows)))
    L=set(range(p))
    A=set()
    H=set()
    done=set()
    def probe(i,j):
        v=ask(i,j)
        U.discard(i)
        if v>=0:
            A.add(i)
            L.discard(j)
            if v==1:
                H.add(j)
                if j in rows[i]:done.add((i,j))
    def pairs(cols):
        for i in sorted(U):
            if rows[i]&cols:probe(i,min(rows[i]&cols))
    pairs(L)
    pairs(H)
    for i in sorted(U):probe(i,min(L) if L else 0)
    if A:
        for j in sorted(L):
            probe(next((i for i in sorted(A) if j in rows[i]),min(A)),j)
        for i in sorted(A):
            for j in sorted(rows[i]&H):
                if (i,j) not in done:probe(i,j)
from itertools import combinations_with_replacement as multisets
from collections import Counter
import sys
print(sys.version)
ct=Counter()
def test(rows,p,a,h):
    n=len(rows)
    A={i for i in range(n) if a>>i&1}
    H={j for j in range(p) if h>>j&1}
    E={(i,j) for i in A for j in rows[i]&H}
    r=len({i for i,j in E})
    c=len({j for i,j in E})
    f,g=len(A)-r,p-c
    opt=n-len(A)+len(E)+max(f,g) if A else n
    seen=set()
    got=set()
    tape=[]
    def ask(i,j):
        seen.add(i)
        tape.append((i,j))
        if i not in A:return -1
        got.add(j)
        return int(j in H)
    schedule(rows,p,ask)
    assert len(seen)==n and (not A or len(got)==p) and E<=set(tape)
    assert len(set(tape))==len(tape)
    assert opt<=len(tape)<=opt+min(f,g,len(E)),(rows,p,A,H,tape,opt)
    if max(map(len,rows))<=1:
        assert len(tape)==opt,(rows,p,A,H,tape,opt)
        ct['row-simple']+=1
    ct['cases']+=1
    ct['positions']+=len(tape)
    ct['oracle']+=opt
    ct['full']+=n*p
    if all(rows):
        ct['opaque_cases']+=1
        ct['opaque']+=n-len(A)+sum(len(rows[i]) for i in A)+sum(any(j not in rows[i] for i in A) for j in range(p))
        ct['joint']+=len(tape)
    ct['tight']+=2*len(tape)==3*opt
    assert ct['cases']<=500000
for p,N in [(1,6),(2,6),(3,5),(4,3)]:
    for n in range(1,N+1):
        for masks in multisets(range(1<<p),n):
            rows=[{j for j in range(p) if m>>j&1} for m in masks]
            for a in range(1<<n):
                for h in range(1<<p):
                    test(rows,p,a,h)
    print(p,ct,flush=True)

