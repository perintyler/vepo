from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import prod,ceil,sqrt,exp,log,log1p
import sys
left=250000
def pay(n):
    global left
    if n<0 or n>left:raise RuntimeError('prior cap')
    left-=n

def test(tag,d,cs,rho):
    T=2**d
    r=ceil(sqrt(d))
    N=len(cs)
    assert sorted(u for c in cs for u in c)==list(range(T))
    assert rho<=F(1,2) and rho*r<=1
    who={u:i for i,c in enumerate(cs) for u in c}
    single={u for u,i in who.items() if len(cs[i])==1}
    # Per mask charge neighbor visits, per-class terms, covariance and
    # paired toggle contributions in postprocessing.
    pay(2**N*(T*d+4*N+2*N*N))
    p=[1-rho**len(c) for c in cs]
    rawvar=total=mean=var=absolute=F()
    es=[]
    z=[]
    rows=[]
    probs=[]
    for mask in range(2**N):
        hit=tuple(bool(mask>>i&1) for i in range(N))
        visible={u:len(c) for i,c in enumerate(cs) if hit[i] for u in c}
        mu=prod(t if h else 1-t for t,h in zip(p,hit))
        total+=mu
        # Compute prediction only from visible classes. If visible, omit own.
        pred=[]
        for u in range(T):
            omit=cs[who[u]] if u in visible else ()
            neighbors=[u^(1<<j) for j in range(d)]
            sizes=[visible.get(v,0) if v not in omit else 0 for v in neighbors]
            pred.append(int(all(sizes) or sizes.count(1)>=r))
        guess=sum(pred)+sum((int(s==1)-pred[u])/p[who[u]] for u,s in visible.items())
        raw=sum(F(1,p[who[u]]) for u,s in visible.items() if s==1)
        rawvar+=mu*(raw-len(single))**2
        res=[int(len(c)==1)-sum(pred[u] for u in c) for c in cs]
        e=[(h/t-1)*v for h,t,v in zip(hit,p,res)]
        assert sum(e)==guess-len(single)
        es.append(e)
        z.append(res)
        probs.append(mu)
        mean+=mu*guess
        var+=mu*sum(e)**2
        absolute+=mu*abs(sum(e))
    assert mean==len(single) and total==1
    for i in range(N):
        for m in range(2**N):
            assert z[m][i]==z[m^(1<<i)][i]
        for j in range(i):
            observed=sum(mu*e[i]*e[j] for mu,e in zip(probs,es))
            toggled=F()
            for m,mu in enumerate(probs):
                if (m>>i|m>>j)&1:continue
                toggled+=mu*(z[m|(1<<j)][i]-z[m][i])*(z[m|(1<<i)][j]-z[m][j])
            assert observed==toggled
            if len(cs[i])>1 and len(cs[j])>1:assert observed==0
    denom=r*rho**2*len(single)
    assert var<=100*denom and absolute<=100*denom
    print(tag,str(rho),'variance',float(var),'raw',float(rawvar),'absolute',float(absolute),'scale',float(denom))

def matching(d):
    T=2**d
    def gen(remaining):
        pay(1)
        if not remaining:yield ();return
        x=min(remaining)
        for e in gen(remaining-{x}):yield ((x,),)+e
        for j in range(d):
            y=x^(1<<j)
            if y in remaining:
                for e in gen(remaining-{x,y}):yield ((x,y),)+e
    laws=list(gen(set(range(T))))
    pay(T*len(laws))
    n=len(laws)
    p=sum((0,) in m for m in laws)
    joint=sum((0,) in m and (1,) in m for m in laws)
    assert p*p<=n*joint and n-p==joint*d
    rows=Counter()
    count=0
    # Sample all but a specified set of at most three vertices.
    for width in [2,3]:
        for U in combinations(range(T),width):
            pay((T+1)*n)
            for law in laws:
                visible=tuple(c for c in law if any(v not in U for v in c))
                left=set(U)-{v for c in visible for v in c}
                if len(left)==2:
                    x,y=sorted(left)
                    if (x^y).bit_count()==1:
                        count+=1
                        rows[(U,visible)]+=1 if (x,y) in law else -1
    assert count>0 and all(v==0 for v in rows.values())
    print('cube',d,'matchings',n,'monomer',p/n,'opp joint',joint/n,'coin records',len(rows))

def large():
    for K in (4,8):
        for d in [32,64,128,256]:
            pay(12)
            T=2**d
            r=ceil(sqrt(d))
            b=round(T*log(T*r)/(K+1))
            q=exp(b*log1p(-1/T))
            j=ceil(log(64/q**2,2))
            if j>=d:continue
            m=2**j
            P=exp(b*log1p(-2/T))
            S=(T-m)*exp(b*log1p(-K/T))+m*(q/sqrt(j)+P)
            rate=(T**(-2/(K+1)))*d**((K-1)/(2*(K+1)))
            print('regime',K,d,j,'pair miss proxy',m*P/2,'adjacent exposure',2*j*q,'expected gap scale',2*(q-P)/S/rate)
print(sys.version)
test('pair',2,[(0,1),(2,),(3,)],F(1,3))
test('sparse',3,[(0,),(1,),(2,3),(4,5,6,7)],F(1,5))
test('mixed',3,[(0,1),(2,6),(4,),(5,),(3,),(7,)],F(1,2))
test('all singleton',3,[(i,) for i in range(8)],F(1,4))
test('all pairs',3,[(i,i+1) for i in range(0,8,2)],F(1,4))
test('star',3,[(0,),(1,),(2,),(4,),(3,7),(5,),(6,)],F(1,7))
matching(2)
matching(3)
large()
print('charged',250000-left)
