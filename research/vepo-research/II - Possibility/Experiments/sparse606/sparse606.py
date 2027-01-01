from cert605 import *
from curve604 import Scalar
def expand(dag,Q,w):
    @cache
    def visit(u):
        if u<2:return {0:1} if u else {}
        i,l,h=dag.nodes[u]
        L,H=visit(l),visit(h)
        w.charge('expand',len(L)+2*len(H))
        A=Counter(H)
        mask=1<<(i-1)
        for m,x in L.items():A[m|mask]+=x
        for m,x in H.items():A[m|mask]-=x
        U={m:x for m,x in A.items() if x}
        w.charge('saved',len(U),400000)
        return U
    total=Counter()
    for u,a in Q.items():
        H=visit(u)
        w.charge('add',len(H))
        for m,x in H.items():total[m]+=a*x
    visit.cache_clear()
    return sum(total.values()),{m:-x for m,x in total.items() if m and x}
def verify(dag,Q,c,F,w):
    q=Counter(Q)
    q[1]-=c
    for m,x in F.items():
        u=0
        for i in sorted(bits(m),reverse=True):
            w.charge('or',1)
            u=dag.make(i+1,u,1)
        q[u]-=x
    assert zero(dag,q,w)
def project(F,B,x,w):
    q=Counter()
    w.charge('project',len(F))
    for m,a in F.items():
        if not m&x and m&~B:q[m&~B]+=a
    return {m:a for m,a in q.items() if a}
def slices(F,B,w):
    x=B
    while True:
        yield x,project(F,B,x,w)
        if not x:break
        x=(x-1)&B
def main():
    p,D,d,Q,T,w=prepare()
    c,F=expand(d,Q,w)
    print('terms',len(F),sum(a<0 for a in F.values()),Counter((m.bit_count(),a<0) for m,a in F.items()))
    verify(d,Q,c,F,w)
    S=solve(len(D),T,w,False)[1]
    B=sum(1<<i for i in S)
    neg=Counter()
    sizes=[]
    bad=0
    for x,G in slices(F,B,w):
        H=[m for m,a in G.items() if a<0]
        bad+=bool(H)
        neg.update(H)
        sizes.append(len(G))
    print('slices',len(sizes),min(sizes),max(sizes),sum(sizes),bad,len(neg))
    print('negative',[([D[i] for i in bits(m)],k) for m,k in neg.most_common(10)])
    print('work',dict(w),len(d.nodes))
if __name__=='__main__':main()
