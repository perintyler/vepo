from paired_costs import Costs,ZERO,shift
from vector198 import at
from products import bits
from prepare_base import Preparation
from edit_routes import Groups,Work,replay,shortest
from closure import _cut,Work as Flow
from collections import Counter
from functools import cache

class Unary(Costs):
    def _direct(self,upper,lower):
        from paired_costs import FORBIDDEN
        terms=[self._cube({b:3,j:12},FORBIDDEN)for b in upper for j in bits(upper[b])]
        root=ZERO
        for t in sorted(terms,key=lambda p:-self.level[p[1]]):root=self._add(root,t)
        return root
def transform(g,fees,w):
    d=Unary(g.pred,w)
    H=d.direct
    for b in reversed(d.order):
        a,c=fees[b]
        H=d._add(H,d._make(d.position[b],[(a,0)]*2+[(c,0)]*2))
    actions=[(b|m,v,1)for v,M in enumerate((g.succ,g.pred))for b,m in M.items()]
    actions.sort(key=lambda t:-t[0].bit_count())
    return d,d.close(H,actions)
def route(d,h,g,x):
    n=at(d,h,x)-h[0]
    acts=[]
    for k in reversed(range(n)):
        for b in g.pred:
            i=b.bit_length()*(-1 if x&b else 1)
            y=replay(g,x,[i])
            if at(d,h,y)==h[0]+k:
                acts.append(i)
                x=y
                break
        else:raise AssertionError()
    return acts,x
def compare(d,H,x,fees):
    @cache
    def rec(i,t):
        if t==1:return None,0
        if i==d.size:return 0,1
        d.work.charge('paired',1,200000)
        b=d.order[i]
        best=None
        ties=0
        for v in (0,1):
            c,u=d._child(t,i,2*int(bool(x&b))+v)
            val,n=rec(i+1,u)
            if not n:continue
            z=c+val+fees[b][v]
            if best==None or z<best:best=z;ties=0
            if z==best:ties+=n
        return best,ties
    v,ties=rec(0,H[1])
    rec.cache_clear()
    return v+H[0],ties

def distributions(d,h,g,weights,r):
    cur=Counter({(h[1],0,0,0,0):1})
    for i,b in enumerate(d.order):
        nxt=Counter()
        for (t,l,k,a,c),m in cur.items():
            d.work.charge("counts",2)
            for v in range(2):
                delta,u=d._child(t,i,2*v)
                if u==1:continue
                row=u,l+delta,k+v*weights[b],a+int(v and not g.pred[b]),c+int(not v and not g.succ[b])
                nxt[row]+=m
                if len(cur)+len(nxt)>250000:raise OverflowError()
        cur=nxt
    return cur
def run(g,fees,S,weights,starts,cert,w):
    d,h=transform(g,fees,w)
    rules=[(-b.bit_length(),j.bit_length())for b,row in g.pred.items() for j in bits(row)]
    flow=Flow()
    v,z,*_=_cut([a-c for a,c in fees.values()],rules,0,0,flow)
    assert h[0]==sum(a for a,c in fees.values())-v
    p=Costs(g.pred,w)
    R=p.distances(g.pred)
    results=[]
    for x in starts:
        val,k=compare(p,R,x,fees)
        assert val==at(d,h,x)
        path,y=route(d,h,g,x)
        assert replay(g,x,path)==y and len(shortest(g,x,y,g.universe,w))==len(path)
        assert sum(f[int(bool(y&b))]for b,f in fees.items())==h[0]
        results.append((len(path),k,x,y,path))
    r=int(cert['regret'][0])
    sets=distributions(d,h,g,weights,r)
    selected=starts[-1]
    wanted=sum(weights[b]for b in bits(selected))
    picked=results[-1][0]
    def summarize(pred):
        c=Counter()
        for (_,l,k,a,b),n in sets.items():
            if pred(k,a,b):c[l]+=n
        return [sum(c.values()),min(c),max(c),sum(i*n for i,n in c.items()),sum(n for i,n in c.items() if i<picked),c[picked]]
    counts=[summarize(fn)for fn in (lambda k,a,b:True,lambda k,a,b:k==wanted,lambda k,a,b:max(a,b)==r)]
    assert counts[0][0]==cert['legal'] and counts[2][0]==cert['endpoint_ties']
    return h[0]//S,results,counts,(d.entries,p.entries,flow.arc_visits)
