from coupled432 import *

def upper(lines):
    H=hull(lines)
    def at(t):
        v=t.numerator
        return Fraction(evaluate(H,t.denominator-v,v),t.denominator)
    return max((at(t),t) for t in [Fraction(0),*knots(H),Fraction(1)])

def maximize(oracle,n,cap,log=False):
    lines=[[] for _ in range(n)]
    lower=(-1,)
    r=Fraction(0)
    for i in range(cap):
        rows=oracle(r)
        for k,(a,b) in enumerate(rows):
            assert min(a,b)>=0
            lines[k].append((a,b))
            lower=max(lower,(a+(b-a)*r,k,r,a,b))
        high,t,j=max((*upper(z),k) for k,z in enumerate(lines))
        if log:print("query",i+1,r,lower,"upper",high,t,j,flush=True)
        assert high>=lower[0]
        if high==lower[0]:return lower,lines
        r=Fraction(1) if i==0 else t
    raise OverflowError("queries")

def encoded(ts,a,b,W):
    M=1+sum(n*max(t.mass[0]) for n,t in ts.items())
    def query(r):
        v=r.numerator
        u=r.denominator-v
        vals=product_min([local(t,u*M*M+M,v*M*M+1,W) for t in ts.values()],W)
        result=[]
        for z,x,y in zip(vals,a,b,strict=True):
            primary,pair=divmod(z,M*M)
            f,g=divmod(pair,M)
            assert primary==f*u+g*v
            result.append((f-x,g-y))
        return result
    return query
def main():
    ts,order,L=load()
    rows=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
    W=Work()
    try:
        ans,lines=maximize(encoded(ts,a,b,W),len(a),32,True)
        print("certified",ans,"support",sorted(set(lines[ans[1]])))
    finally:print("charges",dict(L),dict(W))
if __name__=="__main__":main()
