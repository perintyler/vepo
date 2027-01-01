from audit671 import *
from repair_rules import scope

def simplify(D,w):
    out=[]
    for r in sorted(set(D),key=lambda t:(len(t),sorted(t))):
        w.charge('subset',len(out))
        if not any(a<=r for a in out):out.append(r)
    return tuple(out)

def choose(conditions,w):
    best=None
    seen=set()
    def step(S,d):
        nonlocal best
        if d>400:raise OverflowError("depth")
        if (best is not None and len(S)>=len(best)) or S in seen:return
        seen.add(S)
        w.charge('states',1,200000)
        w.charge('cells',len(S),2000000)
        key=None
        for t in conditions:
            w.charge('test',len(t))
            if any(r<=S for r in t):continue
            candidates=simplify((r-S for r in t),w)
            k=(len(candidates),-len(candidates[0]))
            if key is None or k<key:key,branches=k,candidates
        if key is None:best=S;return
        for r in branches:step(S|r,d+1)
    step(frozenset(),0)
    return best
class Problem:
    def __init__(self,x,F,D,K):
        self.w=Work()
        self.x,self.F,self.D,self.K=x,F,D,K
        self.prices={i:q for i,(_,q,_) in enumerate(K)}
        self.paid=labels(x,self.prices)
        self.call=labels(x,D)
        self.reference=plans(x,F,D,K)
        assert self.reference and sum(map(len,self.reference.values()))<=512
        self.must=set()
        for masks in self.reference.values():
            for z in masks:
                self.must.update(z)
                for j in labels(toggle(x,z),self.prices)^self.paid:self.must.update(scope(self.prices[j]))
        self.sf={r:scope(r) for r in F}
        self.sd={j:scope(r) for j,r in D.items()}
        self.sk={j:scope(r) for j,r in self.prices.items()}
    def oracle(self,S):
        self.w.charge('calls',1,1024)
        self.w.charge('filter',len(self.F)+len(self.D)+len(self.K))
        a=LiftFront(self.x,{r for r,v in self.sf.items() if v<=S},{j:self.D[j] for j,v in self.sd.items() if v<=S},[self.K[j] for j,v in self.sk.items() if v<=S])
        for k,n in a.work.items():self.w.charge(k,n,{'states':200000,'terms':200000,'cells':2000000}.get(k,40000000))
        return a
    def bad(self,S):
        a=self.oracle(S)
        out=[]
        for c,p in sorted(a.plans.items()):
            group=self.reference.get(c,set())
            for j in range(min(p.count,512+len(group))):
                m=a.mask(c,j)
                if m not in group:
                    out.append(m)
                    if len(out)==512:return out
        if not out:
            assert self.reference=={c:{a.mask(c,j) for j in range(v.count)} for c,v in a.plans.items()}
        return out
    def cut(self,m,S):
        y=toggle(self.x,m)
        w=self.w
        w.charge("cut",sum(map(len,self.F))+2*(len(self.D)+len(self.K)))
        lost={v for r,v in self.sf.items() if not valid(y,[r])}
        lost.update(self.sd[j] for j in labels(y,self.D)^self.call)
        lost.update(self.sk[j] for j in labels(y,self.prices)^self.paid)
        q=simplify((r-self.must for r in lost if not r<=S),w)
        assert q and q[0]
        return q
    def optimum(self,verbose=False):
        w=Work()
        requirements=[]
        while True:
            S=choose(requirements,w)|self.must
            bad=self.bad(S)
            if verbose:print('step',len(S),len(bad),len(requirements),dict(w))
            if not bad:break
            for m in bad:
                q=self.cut(m,S)
                if q not in requirements:
                    w.charge("cells",sum(map(len,q)),2000000)
                    requirements.append(q)
        return S,requirements,w
def anchor():
    p,j,V,B,T,D,x,r=next(a for a in samples() if a[:2]==((16,0),5))
    K=[(path,(i,k),n) for path,t,i,k,n in dict(records())[p]]
    return Problem(x,B|T,D,K),B
if __name__=='__main__':
    a,B=anchor()
    print("must",len(a.must),sorted(a.must))
    S,H,w=a.optimum(True)
    print("optimal",len(S),sorted(S),dict(a.w),dict(w))
    for h in H:print("rule",list(map(sorted,h)))
