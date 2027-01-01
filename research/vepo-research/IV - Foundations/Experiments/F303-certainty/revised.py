from certainty import plan
from fractions import Fraction as F
from math import prod
from random import Random
rng=Random(303)
cost=0
def tick(k):
    global cost
    assert cost+k<=680000
    cost+=k
def trial(node,probs,budget,e):
    left=min(100000,680000-cost)
    assert left>0
    q=plan(node,probs,budget,epsilon=e,limit=left)
    tick(q.candidates)
    assert len(set(q.selected))==len(q.selected)==budget
    assert q.probability<=q.upper_bound<=1 and q.probability>=(1-e)*q.upper_bound
    return q
def truth(t,x):
    if type(t)==int:return (x>>t)&1
    a=[truth(c,x) for c in t[1:]]
    if t[0]=='all':return all(a)
    if t[0]=='any':return any(a)
    return any(all(a[i] for i in range(len(a)) if w>>i&1) for w in t[0])
panels=diff=loose=0
for n,count in [(2,10),(3,10),(4,15),(5,15),(6,12),(7,8),(8,3)]:
    for case in range(count):
        t=list(range(n))
        rng.shuffle(t)
        while len(t)>1:
            d=rng.randint(2,min(4,len(t)))
            op=rng.choice(['all','any',tuple(rng.sample(range(1,1<<d),d))])
            t=[(op,*t[:d])]+t[d:]
        rule=t[0]
        p=tuple(F(rng.randint(1,19),20) for i in range(n))
        full=2**n-1
        tick(4**n)
        z=[truth(rule,x) for x in range(full+1)]
        weight=[prod(a if x>>i&1 else 1-a for i,a in enumerate(p)) for x in range(full+1)]
        scores={}
        for m in range(full+1):
            scores[m]=sum(weight[x] for x in range(full+1) if z[x&m]),sum(weight[x] for x in range(full+1) if not z[x|(full^m)])
        for b in range(n+1):
            best=max(sum(v) for m,v in scores.items() if m.bit_count()==b)
            panels+=1
            for e in (F(0),F(2,3)):
                res=trial(rule,p,b,e)
                subset=sum(1<<i for i in res.selected)
                assert scores[subset]==(res.forced_true,res.forced_false)
                assert res.probability<=best<=res.upper_bound
                diff+=res.probability<best
                loose+=res.upper_bound>best
    print(n,panels,diff,loose,cost,flush=True)
for k in (2,4,6,8):
    leaves=[]
    priors=[]
    for i in range(k):
        s=1-F(1<<i,min(4096,16*4**k))
        priors.extend([(s*s-s/2)/(1-s/2),s/2,F(1,2),s/2])
        leaves.append(((3,5,10,9),*range(4*i,4*i+4)))
    assert len({prod(2*priors[4*i+1] for i in range(k) if S>>i&1) for S in range(1<<k)})==1<<k
    tick(1<<k)
    root=leaves[0]
    for node in leaves[1:]:root=('all',root,node)
    v,w=[trial(root,tuple(priors),2*k,e) for e in (F(0),F(1,5))]
    assert w.probability<=v.probability<=w.upper_bound
    print('curve',k,v.candidates,w.candidates,cost,flush=True)
