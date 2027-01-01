from prior216 import fixtures
from overlay_menu import prepare,bill
from closure import _cut,Work as Flow
from order_blocks import Work
from products import bits
from pathlib import Path
from random import Random
import json

def units():
    for s in (Path(__file__).parent.parent/'toll213'/'data.log').read_text().splitlines():
        if s.startswith('graph '):
            _,tag,z=s.split(' ',2)
            yield tag,[m.bit_count()for m in json.loads(z)[1]]
sizes=dict(units())
fees=[0,1,10,100,1000,10000,100000]

def traces():
    rng=Random(226)
    for t,n,g,R,C in fixtures():
        T=[r[:4]for r in R]
        w=Work()
        bases,deleted,witnesses=prepare(g,T,n,w)
        assert len(bases)==1 or len(witnesses)==len(bases)
        assert len(g.ids)==len(sizes[t])
        for kind,h in [('single',[1<<rng.randrange(n)for _ in range(16)]),
                       ('cycle',[witnesses.get(bases[i%len(bases)],(1<<n)-1)for i in range(16)])]:
            yield t,kind,g,sizes[t],T,h,bases,w.copy()

def linear(g,T,h,w):
    A=[]
    for mask in h:
        r=[0]*len(g.ids)
        w.charge('prices',len(T))
        for a,b,c,y in T:
            if y:r[y.bit_length()-1]+=c*(bool(a&mask)-bool(b&mask))
        A.append(r)
    return sum(bill(T,m,0)for m in h),A

def changes(s,x,y):
    return sum(s[b.bit_length()-1]for b in bits(x^y))

def measure(g,s,T,h,plan):
    assert len(plan)==len(h)
    assert all(not x&~g.universe and all(not g.pred[b]&~x for b in bits(x))for x in plan)
    return (sum(bill(T,m,x)for m,x in zip(h,plan)),
            sum(changes(s,x,y)for x,y in zip(plan,plan[1:])))

def cut(g,s,A,k,f,scale=1):
    d=len(s)
    gains=[v*scale for a in A for v in a]
    rules=[(-t*d-b.bit_length(),t*d+j.bit_length())for t in range(len(A))
           for b,m in g.pred.items()for j in bits(m)]
    if k:
        for t in range(1,len(A)):
            for i,size in enumerate(s):
                p=t*d+i
                gains[p]-=size*k
                gains[p-d]-=size*k
                gains.append(2*size*k)
                rules.extend([(-len(gains),p+1),(-len(gains),p-d+1)])
    assert len(gains)<=200000 and len(rules)<=250000
    v,x,adj,pending=_cut(gains,rules,0,0,f)
    assert not pending
    return v,[(x>>(t*d))&g.universe for t in range(len(A))]

def dp(s,T,h,B,k,w):
    D={x:(bill(T,h[0],x),[x])for x in B}
    distance={(x,y):changes(s,x,y)for x in B for y in B}
    for m in h[1:]:
        w.charge('transitions',len(B)**2)
        N={}
        for y in B:
            v,p=min((c+k*distance[x,y],p)for x,(c,p)in D.items())
            N[y]=v+bill(T,m,y),p+[y]
        D=N
    return min(D.values())

def study(t,kind,g,s,T,h,B,w):
    f=Flow()
    old,A=linear(g,T,h,w)
    fixed,p=cut(g,s,[list(map(sum,zip(*A)))],0,f)
    fixed=old-fixed
    assert measure(g,s,T,h,p*len(h))==(fixed,0)
    endpoint=min(sum(bill(T,m,x)for m in h)for x in (0,g.universe))
    floor=sum(min(bill(T,m,x)for x in B)for m in h)
    assert floor<=fixed<=endpoint
    rows=[]
    for k in fees:
        v,plan=cut(g,s,A,k,f)
        cost=old-v
        a,b=measure(g,s,T,h,plan)
        assert cost==a+k*b
        menu,q=dp(s,T,h,B,k,w)
        u,z=measure(g,s,T,h,q)
        assert u+k*z==menu
        assert floor<=cost<=menu<=fixed and (k or floor==cost)
        rows.append([k,cost,menu-cost,b,plan,q])
    print('graph',t,kind,json.dumps([s,h,B,p,rows]))
    print(t,kind,len(B),floor,fixed,endpoint,[r[2]for r in rows],[r[3]for r in rows],f.arc_visits,dict(w))

if __name__=='__main__':
    for args in traces():study(*args)
