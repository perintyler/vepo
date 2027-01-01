from fan558 import *
from affine_sweep import bits
from collections import Counter
D=2094296

def init():
    p,(_,r)=build()
    t,a,b,z=r.lines[81]
    assert b==D-820
    F=p.chunks
    n=p.a.total
    h,q=t.numerator,t.denominator
    N=q*n
    dual=q*a+h*n*(b-D)
    cost=[length*((2*v-n if r.target[j] else n-2*v)*q+h*n) for j,(*_,length,v) in enumerate(F)]
    delta=[v*(-1 if z>>i&1 else 1) for i,v in enumerate(cost)]
    size=[length*(-1 if z>>i&1 else 1) for i,(*_,length,v) in enumerate(F)]
    return p,r,z,N,dual,delta,size

if __name__=='__main__':
    p,r,z,N,dual,c,d=init()
    print('dual',dual/N,'loss',sum(-x for x in c if x<0)/N)
    for u in [0,1e-7,1e-6,1e-5,1e-4,1e-3,1e-2,1e-1,1]:
        J=[i for i,v in enumerate(c) if v/N<=u]
        print(u,len(J),sum(d[j] for j in J if d[j]>0),sum(d[j] for j in J if d[j]<0))
    print('small',[(i,round(c[i]/N,8),d[i]) for i in sorted(range(len(c)),key=c.__getitem__)[:32]])
    print('cross',[(j,c[j]/N,d[j],p.chunks[j][:4]) for j in bits(z^r.lines[80][3])])
