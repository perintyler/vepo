from dual595 import *
def clauses(dag,B):
    d,b=compact(dag,B,True)
    w=Work()
    M={u:tuple(sorted(minimal(d,u,w))) for u in set(b.values())}
    print('clause discovery',len(M),len(d.nodes),len(d.ops),dict(w))
    return {t:M[u] for t,u in b.items()}

def remove(M,w):
    rows=set()
    for V in M.values():
        if len(V)<2:continue
        S=reduce(int.__and__,V)
        rows.add(tuple(sorted(x^S for x in V)))
    def implies(V,U):
        w.charge('dominance',len(V)*len(U))
        return all(any(x&y==y for y in U) for x in V)
    L=sorted(x for x in rows if not any(y!=x and implies(y,x) for y in rows))
    print('choices',len(rows),len(L),Counter(map(len,L)),[min(map(int.bit_count,x)) for x in L][:50])
    best=reduce(int.__or__,(min(x,key=int.bit_count) for x in L),0)
    def solve(S,T):
        nonlocal best
        w.charge('visits',1)
        if S.bit_count()>=best.bit_count():return
        J=[]
        for row in T:
            w.charge('options',len(row))
            if any(v&S==v for v in row):continue
            U=sorted({x&~S for x in row},key=lambda x:(x.bit_count(),x))
            if (S|U[0]).bit_count()>=best.bit_count():return
            J.append((U[0].bit_count(),-len(U),U,row))
        if not J:
            best=S
            return
        lower=0
        union=0
        J.sort(reverse=True)
        for n,_,U,row in J:
            q=reduce(int.__or__,U)
            if q&union:continue
            lower+=n
            union|=q
        if lower+S.bit_count()>=best.bit_count():return
        for x in J[0][2]:
            solve(S|x,[v[-1] for v in J[1:]])
    solve(0,L)
    return best

def check(dag,B,S,w):
    for f in set(B.values()):
        if f<2:continue
        A,z=residual(dag,f)
        while z>=2:
            w.charge('verify',1)
            i,l,h=dag.nodes[z]
            z=l if S>>(i-1)&1 else h
        assert z==0

def main():
    p,D,A,rows,dag,B=derived()
    dag.ops.clear()
    dag,B=compact(dag,B)
    P={t:f for t,f in B.items() if pay<=t<TRUE}
    print('live',len(dag.nodes),len(set(B.values())))
    stats(dag,P,D)
    dag.ops.clear()
    M=clauses(dag,B)
    for T in [P,B]:
        w=Work()
        try:
            N={t:M[t] for t in T}
            print('total',sum(map(len,N.values())),len(set(sum(N.values(),()))))
            S=remove(N,w)
            print('removed',S.bit_count(),[D[i] for i in bits(S)])
            check(dag,T,S,w)
        finally:print('work',dict(w),len(dag.nodes))
if __name__=='__main__':main()
