from proof618 import *
from caller_propagation import PAY
from functools import cache
from guarded_reach import Diagram
from demand_learning import witness

def count(d,u):
    @cache
    def visit(v):
        if v<2:return v
        i,l,h=d.nodes[v]
        return sum(visit(t)<<(d.nodes[t][0]-i-1) for t in [l,h])
    return visit(u)<<(d.nodes[u][0]-1)

def joint(d,s):
    @cache
    def copy(u):
        if u<2:return u
        i,l,h=s.dag.nodes[u]
        return d.make(i,copy(l),copy(h))
    return {j:copy(u) for j,u in s.roots.items()}

def shift():
    inv,K,rules,extra=load()
    q=SimpleNamespace(**vars(inv))
    q.clauses=inv.clauses+extra
    a,b=1601,1597
    v=1879
    n=inv.problem.a.total
    i=sum(2*row[5]!=n for row in K[:b])
    s=LearnedSelector(inv,'new')
    d=Diagram(len(s.inputs))
    old=joint(d,s)
    u=d.apply(inverter(d)(old[2209]),old[1883])
    r=d.literal(1+s.inputs.index(a))
    assert not d.apply(r,inverter(d)(u))
    incidental=d.apply(u,inverter(d)(r))
    mask=witness(d,incidental,Work())
    example={j for k,j in enumerate(s.inputs) if mask>>k&1}
    print('caller',count(d,u),'incidental',count(d,incidental),'example',sorted(example))
    print('ratio',float(count(d,u)/2**d.n))
    print('chunks',[(j,K[j][4]*(n-2*K[j][5])/n) for j in (a,b)],'payment',i)
    old[v]=d.apply(old[v],u,True)
    old[PAY+i]=d.apply(old.get(PAY+i,0),u,True)
    t=LearnedSelector(q,'new')
    assert s.inputs==t.inputs and s.weights==t.weights and s.base==t.base
    new=joint(d,t)
    diff=[(j,old.get(j,0),new.get(j,0)) for j in sorted(new.keys()|old.keys()) if old.get(j,0)!=new.get(j,0)]
    print('diff',len(diff),diff[:20],len(d.nodes),len(d.ops))
    print('work',dict(t.work))
    for demands in [set(),example,{a},inv.newer]:
        raw,x=s.model(demands)
        val,y=t.model(demands)
        print('case',len(demands),float((val-raw)/n),[j for j in x if x[j]!=y[j]])
if __name__=='__main__':shift()
