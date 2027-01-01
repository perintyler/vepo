from moments import *
from series import solve,value
from trace_product import factor_counts
from random import Random

def checker(F,variables,g,k):
    nodes=[{}]
    for a in product((0,1),repeat=len(variables)):
        row=dict(zip(variables,a))
        mask=tuple(int(not any(row.get(i)==x for i,x in clause)) for clause in F)+(0,)
        p=0
        for bit in mask:
            if bit not in nodes[p]:
                nodes[p][bit]=len(nodes)
                nodes.append({})
            p=nodes[p][bit]
    return nodes

def build(F,n,k):
    T=[]
    starts={}
    final={}
    for g in range(k):
        trie=checker(F,range(g,n,k),g,k)
        states={(0,1):len(T)}
        starts[len(T)]=1
        T.append([])
        for pos in range(k*(len(F)+1)):
            nxt={}
            for (node,allones),i in states.items():
                for bit in (0,1):
                    v=node
                    if pos%k==g and v!=-1:
                        v=trie[v].get(bit,-1)
                    r=allones & bit if g==1 else 1
                    if pos%k==k-1:
                        if g==1 and r:
                            v=-1
                        r=1
                    key=v,r
                    if key not in nxt:
                        nxt[key]=len(T)
                        T.append([])
                    T[i].append((bit,nxt[key],1))
            states=nxt
        for (node,_),i in states.items():
            if (node!=-1)==(g==0):
                if g==0:
                    final[i]=1
                for j in range(1,4 if g==0 else 3):
                    T[i].append((0,len(T),1))
                    i=len(T)
                    T.append([])
                    if g or j==3:
                        final[i]=1
    assert len(T)<=1000
    return T,starts,final

def expand(A):
    T,v,b=A
    S=Counter()
    def visit(i,w):
        if i in b:
            S[w]+=1
        for a,j,_ in T[i]:
            visit(j,w+(a,))
    for i in v:
        visit(i,())
    return S

def trial(F,n,k,c):
    A=build(F,n,k)
    S=expand(A)
    assert max(S.values())==k-1
    sat=any(all(any(x[i]==v for i,v in e) for e in F) for x in product((0,1),repeat=n))
    assert sat==(factor_counts(S,{0:1,1:1}) is None)
    p=numerator(A,0,k-1,c)
    assert bool(p)==sat,(p,F)
    if sat:
        assert min(p)==(len(F)+1)*k+1
    if c['tested']<4:
        s=Counter()
        assert (solve(A,{0:1,1:1},k-1,s)=='yes')== (not sat)
        c['basis_checks']+=1
        c['basis_work']+=sum(s.values())
    c.update(tested=1,sat=int(sat),unsat=int(not sat),states=len(A[0]),words=len(S))

rng=Random(630)
for k,limit,reps in [(2,3,100),(3,2,32)]:
    c=Counter()
    for j in range(reps):
        n=rng.randint(k,k+2)
        F=[tuple((i,x) for i,x in enumerate(rng.choices((0,1,2),k=n)) if x!=2)
           for _ in range(rng.randint(1,limit))]
        trial(F,n,k,c)
    print(k,c,flush=True)
