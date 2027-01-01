from route221 import *
import sys,scipy,numpy as np
from scipy.optimize import linprog
from math import gcd,lcm
from functools import reduce
from fractions import Fraction
from warnings import filterwarnings
from scipy.optimize import OptimizeWarning

def lp(c,**kw):
    filterwarnings("ignore",category=OptimizeWarning,message="Unrecognized options detected.*")
    r=linprog(c,method='highs-ds',options=dict(threads=1,maxiter=5000),**kw)
    if not r.success:raise ArithmeticError(r.message)
    return r

def closure(p,t):
    found=set()
    def add(u):
        if u>1 and u not in found:
            found.add(u)
            _,a,b=p.nodes[u]
            add(a)
            add(b)
    add(t)
    return sorted(found)

def oracle(p,t,seq,s,W,w):
    # Minimize s * (bias + price), paying nonnegative penalties away from free choices.
    x=sum(1<<i for i,c in enumerate(W[1:])if s*c<0)
    baseline=s*W[0]+sum(min(0,s*c)for c in W[1:])
    inf=1+sum(abs(c)for c in W)
    d={0:inf,1:0}
    w.charge("node",len(seq))
    for u in seq:
        i,a,b=p.nodes[u]
        c=s*W[i]
        d[u]=min(d[a]+max(0,-c),d[b]+max(0,c))
    u=t
    while u>1:
        i,a,b=p.nodes[u]
        if d[u]==d[a]+max(0,-s*W[i]):
            x&=~(1<<(i-1))
            u=a
        else:
            x|=1<<(i-1)
            u=b
    assert u==1 and s*(W[0]+sum(W[b.bit_length()]for b in bits(x)))==baseline+d[t]
    return baseline+d[t],x

def infeasible(S,F,w):
    M=np.vstack([np.asarray(F,dtype=float).T,np.ones(len(S))])
    c=lp(np.zeros(len(S)),A_eq=M,b_eq=[0]*(len(M)-1)+[1])
    support=[i for i,v in enumerate(c.x)if v>1e-9]
    w.charge("rational",len(M)*(len(support)+1)**2)
    rows=[[Fraction(int(r[j]))for j in support]+[Fraction(i==len(M)-1)]for i,r in enumerate(M)]
    for j in range(len(support)):
        a=next(i for i in range(j,len(rows))if rows[i][j])
        rows[a],rows[j]=rows[j],rows[a]
        rows[j]=[z/rows[j][j]for z in rows[j]]
        for i in range(len(rows)):
            if i!=j and rows[i][j]:
                rows[i]=[x-rows[i][j]*y for x,y in zip(rows[i],rows[j])]
    weights=[rows[i][-1] for i in range(len(support))]
    assert all(v>0 for v in weights) and sum(weights)==1
    assert all(sum(F[i][j]*z for i,z in zip(support,weights))==0 for j in range(len(F[0])))
    den=lcm(*(x.denominator for x in weights))
    return [(S[i],int(v*den))for i,v in zip(support,weights)]
def solve(p,L,J,seed,w):
    if not all(L):return "constant",L.index(0)
    seq=[closure(p,t)for t in L]
    coords=[b.bit_length()for b in bits(J)]
    S=list(dict.fromkeys(seed))
    for i in range(200):
        F=[[s]+[s*int(bool(x>>(k-1)&1))for k in coords]for s,x in S]
        w.charge("lp_input",len(F)*(len(coords)+2))
        M=np.array([[-a for a in r]+[1]for r in F],dtype=float)
        r=lp([0]*(len(coords)+1)+[-1],A_ub=M,b_ub=np.zeros(len(F)),bounds=[(-len(coords)-1,len(coords)+1)]+[(-1,1)]*len(coords)+[(0,1)])
        w.charge("iterations",r.nit)
        if r.x[-1]<1e-9:return "no",infeasible(S,F,w)
        W=[0]*(p.n+1)
        for j,a in zip([0]+coords,r.x[:-1]):W[j]=round(a*1e8)
        v=[oracle(p,t,h,s,W,w)for t,h,s in zip(L,seq,(1,-1))]
        if i%10==0:print("round",i,len(S),r.x[-1],min(v)[0],flush=True)
        if min(v)[0]>0:
            for k in range(28):
                small=[round(x*(2**k)/1e8)for x in W]
                if all(oracle(p,t,h,s,small,w)[0]>0 for t,h,s in zip(L,seq,(1,-1))):
                    W=small
                    break
            m=reduce(gcd,W)
            return "yes",[a//m for a in W]
        for (score,x),s in zip(v,(1,-1)):
            if score<=0:
                assert (s,x)not in S
                S.append((s,x))
    raise OverflowError("rounds")

if __name__=='__main__':
    print(sys.version,scipy.__version__,np.__version__)
    for (t,n,g,R,C),(tag,(J,cert))in zip(fixtures(),saved(),strict=True):
        assert t==tag
        if t not in ('604','168','240'):continue
        A=Model(n,g,R,Work())
        p,L=project(A,J)
        seed=[(s,x&J)for _,Z in cert for s,x in zip((1,-1),Z)]
        w=Work()
        try:
            status,data=solve(p,L,J,seed,w)
            print(t,status,json.dumps(data,separators=(',',':')),w,flush=True)
        except Exception:
            import traceback
            traceback.print_exc()
            print('failed',t,w)
