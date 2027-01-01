from probe405 import *
from itertools import accumulate
class Budget(Counter):
    def pay(self,unit,n):
        self[unit]+=n
        if sum(self.values())>40000000:
            raise OverflowError

def positive_order(t,s):
    a=[]
    while t is not True:
        i,b=t
        a.append(i)
        t=b[s[i]]
    assert sorted(a)==list(range(len(s)))
    return a

def tails(n,rows,b):
    w=0
    loads=[0]*n
    L=[0]*n
    for j in range(n-1,-1,-1):
        if j not in rows:
            continue
        for mismatch,mass in rows[j]:
            w+=mass
            for i in mismatch:
                loads[i]+=mass
            b.pay("incidence",len(mismatch))
        v=w
        b.pay("tail_cells",n)
        for k,x in enumerate(sorted(loads,reverse=True)):
            L[k]=max(L[k],v)
            v-=x
    return sum(L),sum(max(0,w-x) for x in accumulate([0]+sorted(loads,reverse=True)[:-1]))

def bound(D,R,orders,b):
    if not R:
        return [0]*4
    n=len(orders[D[0]])
    assert n
    last=defaultdict(lambda:defaultdict(list))
    near=defaultdict(lambda:defaultdict(list))
    for s,w in R.items():
        m=[]
        for d in D:
            bad=tuple(i for i,k in enumerate(orders[d]) if d[k]!=s[k])
            m.append((bad[0],-len(bad),d,bad))
        b.pay("comparisons",n*len(D))
        for key,group in ((lambda x:x[:2],last),(lambda x:(x[1],x[0]),near)):
            j,v,d,M=max(m,key=key)
            group[d][j].append((M,w))
    def evaluate(group):
        a,z=zip(*(tails(n,r,b) for r in group.values()))
        return sum(a),sum(z)
    L,U=evaluate(last)
    N,V=evaluate(near)
    return [U,L,V,N]

def branch(D,R,orders,b):
    n=len(D[0])
    W=sum(R.values())
    best=10**50
    simple=10**50
    for i in range(n):
        v=m=W
        for a in set(x[i] for x in D):
            E=tuple(d for d in D if d[i]==a)
            S={s:w for s,w in R.items() if s[i]==a}
            b.pay("split",len(D)+len(R))
            m+=sum(S.values())
            v+=max(bound(E,S,{d:tuple(j for j in orders[d] if j!=i) for d in E},b))
        best=min(best,v)
        simple=min(simple,m)
    return simple,best
