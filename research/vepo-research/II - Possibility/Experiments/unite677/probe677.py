from unite677 import *
from sample666 import signed
def compare(a,x,g,w):
    assert valid(x,g)
    actual=plans(x,a.F,a.D,a.K)
    return len(actual),sum(map(len,actual.values())),actual==a.reference
def probe():
    a,B=anchor()
    m,M=cached()
    V,f,d=inputs()
    w=Work()
    P,N,C,extra=predicates(a,B,m,M,w)
    G=P|N|C|f["A"]
    for k,g,rows in [('single',G,extra[0]),('optional',P|N|f["A"],C),('pins',P|f["A"],N)]:
        fixed,_=simplify_units(sorted(g),w)
        for r in sorted(rows):
            if set(r)&fixed:continue
            u=Work()
            x=model(V,sorted(g),r,[{i for i in V if a.x[i]}],u)
            for key,n in u.items():w.charge(key,n)
            if x is None:print(k,r,"conflict",dict(u));continue
            assert not valid(x,[r])
            source=signed(d["maps"],labels(x,d["maps"]))
            visible=simplify_units(sorted(g|{r}|source),w) is None
            print(k,r,'hamming',sum(a.x[i]!=x[i] for i in V),'visible',visible,compare(a,x,g,w),dict(u))
    print('total',dict(w))
if __name__=='__main__':probe()
