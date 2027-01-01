from columns import *

def oracle():
    for graph,m,forms in [([[(1,1)],[]],[1,2],{2:1}),([[],[],[]],[3,5,6],{4:3})]:
        t=Router(len(m),{(b'main' if i==0 else bytes([i])):i for i in range(len(m))},graph,m,forms,False)
        H,C=setup(t)
        for x in range(1<<t.d.n):
            for U in range(1<<t.d.n):
                feasible=any(not U&(x^t.anchor(k)) for k in range(t.size))
                assert (solve(t,H,C,U,x,Counter()) is not None)==feasible

def packed(t,table):
    H,C=setup(t)
    P=((1<<t.d.n)-1)^H
    count=1<<P.bit_count()
    ALL=(1<<count)-1
    Q={b:sum(1<<k for k in range(count) if k&(1<<i)) for i,b in enumerate(bits(P))}
    W={b:union(1<<j for row in table.values() for j,v in enumerate(row)
               if t.d.apply(row[b.bit_length()-1],v)) for b in bits(P)}
    D=H&~union(W.values())
    print('common',labels(D))
    assert D.bit_count()==6
    for c in shifts(C):
        m=revealed(t.d,t.primary_reads,c)
        seen={b:union(Q[a] for a,v in W.items() if not m&a and b&v) for b in bits(P)}
        left=ALL
        for z in shifts(D):
            need=P&~revealed(t.d,t.primary_reads,c^z)
            change=t.fill(z,H)
            bad=union(seen[b]&(Q[b]^(ALL if b&change else 0)) for b in bits(need))
            left&=bad
        if left:yield c,left

def unpack(k,P):
    return sum(b for i,b in enumerate(bits(P)) if k&(1<<i))

if __name__=='__main__':
    oracle()
    t=Groups('513')
    table=collect(t)
    H,C=setup(t)
    P=((1<<t.d.n)-1)^H
    failures=list(packed(t,table))
    print('incomplete',len(failures),sum(v.bit_count() for c,v in failures),len(t.d.nodes),len(t.d.ops))
    w=Counter()
    rng=Random(10801)
    for _ in range(160 if failures else 0):
        if t.d.visits>=7500000:break
        c,f=rng.choice(failures)
        q=unpack(rng.choice(tuple(bits(f))).bit_length()-1,P)
        h=(rng.getrandbits(t.d.n)&H&~C)|c
        x=h|((q^t.fill(h,H))&P)
        result=example(t,x,w)
        if result:
            print('conflict',result)
            break
    print(w,t.d.visits)
