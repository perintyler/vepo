from mix592 import *
def solve(bases):
    domains=[set(z[-2]) for z in bases]
    U=domains[1]
    p=bases[0][0]
    N=p.a.total
    G=[Rewards(B,A) for *_,B,A in bases]
    rng=Random(592)
    w=Work()
    outcome=Counter()
    delta=[]
    for k in range(104):
        if k<4:
            target=[{1431},{1601},{1431,1601},U][k]
            R={j:10**7*N*int(j in target) for j in U}
        else:R={j:N*rng.randint(1,3*p.chunks[j][4]) for j in sorted(U)}
        d=3
        values=[]
        for i,solver in enumerate(G):
            g,S=solver.flow(R,d)
            assert solver.direct(R,d)==g
            p,C,J,ix,K,trans,P,M,B,A=bases[i]
            E=S&K
            Y=S.intersection(J).union(*(trans[j] for j in E))
            v,x=ix.model(Y)
            y=assignment(x,join(M[j] for j in E))
            live=labels(p.chunks,y)
            actual={j for j in U if live[j]}
            score=sum(R[j] for j in actual)-d*(cost(p,y)-ix.loss)
            assert S<=actual and all(satisfies(c,y) for c in C)
            if i:assert not y[2209]
            assert g==sum(R[j] for j in S)-d*sum(v for group,v in A.items() if group&S)
            assert g==sum(R[j] for j in S)-d*(cost(p,y)-ix.loss)
            w.charge('direct',len(C)+3*len(p.chunks))
            values.append((g,score,len(actual)))
        a,b=values
        assert max(a[0],b[0])==max(a[1],b[1])
        if k<4:print('example',k,[(v/N/d,s/N/d,n) for v,s,n in values])
        else:
            outcome[(a[0]>b[0])-(a[0]<b[0])]+=1
            delta.append((b[0]-a[1])/N/d)
    print(outcome,min(delta),max(delta),sum(t>0 for t in delta),dict(w))
    for g in G:print(g.cut,dict(g.w))
if __name__=='__main__':solve([domain(),reach()])
