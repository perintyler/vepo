from test639 import *
for pair,V,C,E,D,M in formulas():
    if pair not in [(16,8),(16,0)]:continue
    G=guards()[pair]
    for layer,F in enumerate([C,C+E]):
        w=Work()
        seq,f=search(F,D,G,w)
        c,P=seq[0]
        assert len(P)==2
        S=scope(c)-set(map(abs,P))
        assert len(S)==1
        T=F+G[1:]+[toggled(r,S) for r in F+G if scope(r)&S]
        for r in D.values():
            if scope(r)&S:
                T.extend([tuple(-t for t in q) for q in [r,toggled(r,S)]])
        x=model(V,T,c,M,w)
        if x is None:
            print("blocked",*pair,layer,dict(w))
            continue
        y=apply(x,seq)
        z=toggle(x,S)
        assert valid(x,F) and not valid(x,G) and valid(y,F+G) and valid(z,F+G)
        assert labels(x,D)==labels(y,D)==labels(z,D)
        dag,roots=family(V,F,G,D,seq,w)
        print("gap",*pair,layer,sum(x[i]!=y[i] for i in V),actual(dag,roots,x),sorted(i for i in V if x[i]),dict(w))
