from linked421 import *
r=Random(419)
L=Lim()
for _ in range(60):
    ts=[]
    for n in (2,3):
        a={b'a'*n}
        b={b'b'*n,b'c'*n}
        c=Counter({s:r.randrange(1,10) for s in sorted(a|b|{b'd'*n})})
        t=Table(n,a,b,c,L)
        old=t.index[next(iter(a))]
        ts.append((t,old))
    curves=[option(t,o,(0,0),L) for t,o in ts]
    rest=[r.randrange(12) for _ in range(7)]
    opt,out=outside(curves+[rest],L)
    for h in [0,1,3,5,10]:
        A,B=[reverse_slice(*ts[i],opt,out[i],6,h,L) for i in range(2)]
        live={(0,0)}
        for k in range(1,7):
            nxt=set()
            for x,y in live:
                for u in [0]+list(onebits((ts[0][0].opt^x)<<8 | (ts[1][0].opt^y))):
                    a,b=x|(u>>8),y|(u&255)
                    v=rest[-1-k+a.bit_count()+b.bit_count()]
                    v+=sum(t.choose(old^t.opt^s)[0] for (t,old),s in zip(ts,(a,b)))
                    if v-opt[-1-k]<=h:nxt.add((a,b))
            live=nxt
        assert (linked([A,B],opt,rest,6,h,L)[0]==6)==bool(live)
print("checked",dict(L))
