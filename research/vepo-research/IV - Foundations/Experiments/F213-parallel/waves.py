from itertools import permutations
from random import Random
r=Random(213)
ops=0
def step():
    global ops
    assert ops<320000
    ops+=1
W=[sum(1<<(i*4+j) for i,j in enumerate(p)) for p in permutations(range(4))]
best=16
for Q in range(1<<16):
    step()
    if len({Q&w for w in W})<24:continue
    loss=max((Q&~w).bit_count() for w in W)
    if loss<best:best=loss;witness=Q
print('K44',best,witness,ops)
for d in (2,3,4,5,8,12):
    for n in (16,40,128):
        hi=0
        for run in range(25):
            A=[set() for i in range(n*2)]
            P=[]
            for j in range(d):
                x=list(range(n,2*n))
                r.shuffle(x)
                if j==0:P=x+[x.index(i) for i in range(n,2*n)]
                for i,v in enumerate(x):
                    if not j or r.randrange(4):
                        A[i].add(v)
                        A[v].add(i)
            budget=sum(map(len,A))//2-n
            cost=t=0
            L=set(range(2*n))
            while L:
                step()
                t+=1
                blocked=set()
                selected=[]
                for v in sorted(L):
                    if v in blocked or any(len(A[u])<len(A[v]) for u in A[v]):continue
                    selected.append(v)
                    D={v}
                    for _ in range(3):D|={u for w in D for u in A[w]}
                    blocked|=D
                assert selected
                old=sum(map(len,A))
                spend=sum(len(A[v])-1 for v in selected)
                cost+=spend
                for v in selected:
                    for w in (v,P[v]):
                        L.remove(w)
                        for u in A[w]:A[u].remove(w)
                        A[w].clear()
                assert 2*spend<=(old-sum(map(len,A)))//2-len(selected)
            assert t<=(1+d+d*d+d**3)*((1<<d)-1)
            assert 2*cost<=budget
            hi=max(t,hi)
        print(d,n,hi,ops,flush=True)
