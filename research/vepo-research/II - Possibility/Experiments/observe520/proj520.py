from guarded_reach import Diagram,digit
from spelling_cost import Work,bits
from spelling_cover import hit
from itertools import product
from functools import cache
from pathlib import Path
from operator import or_
from functools import reduce
import json

def load():
    rep,out,_,_=json.loads(Path(__file__).with_name('fronts.log').read_text())
    return sum(1<<(j-1) for j in set(rep.values())),out

def make(active,out,w):
    dag=Diagram(active.bit_length())
    def threshold(cols,a,b):
        terms=[(j.bit_length(),x-y) for j,x,y in zip(cols,a,b) if x!=y and j]
        @cache
        def go(i,c):
            w.charge('affine',1,400000)
            if i==len(terms):return int(c>0)
            j,v=terms[i]
            return dag.make(j,go(i+1,c),go(i+1,c+v))
        root=go(0,a[0]-b[0])
        go.cache_clear()
        return root
    groups=[]
    for n,d,C,cols,F in out:
        root=0
        for x,m in C:
            root=dag.apply(root,dag.cube(active^m,x),True)
        loss=[]
        for a in F:
            bad=0
            for b in F:
                if a!=b:bad=dag.apply(bad,threshold(cols,a,b),True)
            loss.append(dag.apply(root,bad))
        groups.append(tuple(loss))
    return dag,groups

def projector(dag,w):
    @cache
    def visit(q,S):
        w.charge('search',1,400000)
        if q<2 or S==dag.supports[q]:return q
        i,l,h=dag.nodes[q]
        a,b=visit(l,S&dag.supports[l]),visit(h,S&dag.supports[h])
        if digit(i)&S:return dag.make(i,a,b)
        return dag.apply(a,b,True)
    def project(q,S):return visit(q,S&dag.supports[q])
    def conflict(loss,S):
        common=1
        for q in loss:
            common=dag.apply(common,project(q,S))
            if not common:return None
        on=0
        while common>1:
            i,l,h=dag.nodes[common]
            if not l:on|=digit(i)
            common=l or h
        @cache
        def lift(q):
            w.charge('lift',1)
            if not q:return None
            if q==1:return on
            i,l,h=dag.nodes[q]
            b=digit(i)
            if b&S:return lift(h if on&b else l)
            x=lift(l)
            if x is not None:return x
            x=lift(h)
            return x|b if x is not None else None
        ans=tuple(map(lift,loss))
        lift.cache_clear()
        diff=reduce(or_,(x^ans[0] for x in ans))
        assert diff and not S&diff
        return diff,ans
    return conflict

def validate(record,sol):
    n,d,C,cols,F=record
    for j,x in enumerate(sol):
        assert any(x&~m==v for v,m in C)
        costs=[sum(y for b,y in zip(cols,row) if not b or b&x) for row in F]
        assert costs[j]>min(costs)

def minimum(active,out,w):
    support=reduce(or_,(sum(cols) for n,d,C,cols,F in out),0)
    dag,groups=make(active,out,w)
    w['nodes']=len(dag.nodes)
    w['apply']=len(dag.ops)
    conflict=projector(dag,w)
    clauses=set()
    witnesses=[]
    def probe(i,S):
        z=conflict(groups[i],S)
        if z is not None:validate(out[i],z[1])
        return z
    for bit in bits(support):
        for i,record in enumerate(out):
            if bit not in record[3]:continue
            z=probe(i,active^bit)
            if z:
                assert z[0]==bit
                clauses.add(bit)
                witnesses.append((i,bit,z[1]))
                break
    forced=sum(clauses)
    while True:
        w.charge('master',1)
        S=hit(clauses,{b:1 for b in bits(active)},w)
        for i in range(len(groups)):
            z=probe(i,S)
            if z:
                free=z[0]
                for b in list(bits(free)):
                    if free&b:
                        smaller=probe(i,(active^free)|b)
                        if smaller:z=smaller;free=z[0]
                assert not free&S
                clauses.add(free)
                witnesses.append((i,*z))
                break
        else:
            w['final_nodes']=len(dag.nodes)
            w['final_apply']=len(dag.ops)
            return support,forced,S,witnesses

def main():
    active,out=load()
    w=Work()
    try:support,forced,S,witnesses=minimum(active,out,w)
    finally:print('work',dict(w))
    for s in [active,support,forced,S]:print('bits',s.bit_count(),[b.bit_length()-1 for b in bits(s)])
    for v in witnesses:print('conflict',*v)
if __name__=='__main__':main()
