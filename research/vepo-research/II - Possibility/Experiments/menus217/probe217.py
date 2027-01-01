from prior216 import *
for t,n,g,R,_ in fixtures():
    P=union(y for a,b,c,y,m in R if c and a&~b)
    N=union(y for a,b,c,y,m in R if c and b&~a)
    J={b:(b|g.pred[b])&N for b in bits(P)}
    d={0}
    for v in sorted(set(J.values())):
        d|={s|v for s in d}
        if len(d)>20000:break
    print(t,P.bit_count(),N.bit_count(),len(set(J.values())),len(d))
