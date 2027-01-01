from collections import Counter,defaultdict
from functools import cache
from random import Random
from math import log2
from item_family import relation,segments
from joint_profile import recover,models
from visit_route import REFS
from line_edits import read_snapshot
from order_blocks import Work
from source_ordinal import quotient
from guarded_reach import Diagram
from spelling_cost import bits
import inspect,visit_route,attachment_check

def sub(clauses,rep):
    out=set()
    for c in clauses:
        row={rep[v] if v>0 else -rep[-v] for v in c}
        if not any(-i in row for i in row):out.add(tuple(sorted(row)))
    return sorted(out)

def raw(old,new,w):
    paths=sorted(old.keys()|new.keys())
    flags=[p for p in paths if old.get(p,b'')!=new.get(p,b'')]
    digit={p:i+1 for i,p in enumerate(flags)}
    streams=[[(-digit[p],old.get(p,b'')),(digit[p],new.get(p,b''))] if p in digit else [(0,old[p])] for p in paths]
    C=relation(old,new,paths,streams,w)
    return flags,C

def projected(old,new,flags,w):
    paths,labels,streams=segments(old,new,w)
    c=relation(old,new,paths,streams,w)
    rep={i+1:flags.index(paths[p])+1 for i,p in enumerate(labels)}
    return sub(c,rep)

def partition(variables,C,w):
    def rec(rows,freedom,yes):
        w.charge('nodes',1,400000)
        if not rows:
            w.charge('cubes',1,100000)
            yield frozenset(yes),frozenset(freedom)
            return
        if any(not row for row in rows):return
        size=min(map(len,rows))
        w.charge('prop',sum(map(len,rows)))
        freq=Counter(abs(i) for row in rows if len(row)==size for i in row)
        j=min(freq,key=lambda j:(-freq[j],j))
        for g in [-j,j]:
            child=[tuple(x for x in row if x!=-g) for row in rows if g not in row]
            yield from rec(child,freedom-{j},yes|({j} if g>0 else set()))
    return list(rec(C,set(variables),set()))

def bdd(rep,A,B,C):
    n=len(rep)
    size=Counter(rep.values())
    order=sorted(rep,key=lambda i:(-size[rep[i]],rep[i],i))
    lookup={v:i+1 for i,v in enumerate(order)}
    dag=Diagram(n)
    def index(c):return lookup[abs(c)]*(1 if c>0 else -1)
    def build(R):
        answer=1
        for row in sorted([tuple(sorted(map(index,r),key=abs)) for r in R],key=lambda c:(max(map(abs,c)),c)):
            lit=0
            for j in row:lit=dag.apply(lit,dag.literal(j),True)
            answer=dag.apply(answer,lit)
        return answer
    ties=[c for i,j in rep.items() if i!=j for c in [(-i,j),(-j,i)]]
    r=build(A)
    assert r==build(B)==build(list(C)+ties)
    @cache
    def count(q):
        if q<2:return q
        j,a,b=dag.nodes[q]
        return sum(count(k)<<(dag.nodes[k][0]-j-1) for k in (a,b))
    return count(r)<<(dag.nodes[r][0]-1),len(dag.nodes),len(dag.ops)

def physical(rep,yes):
    return sum(1<<(i-1) for i,j in rep.items() if j in yes)

def direct(old,new,flags,rep,cubes,w):
    # Relax only the per-batch file count. Check via the independent route scanner.
    src=inspect.getsource(visit_route.replay)
    assert src.count('<= 8')==1
    env=vars(visit_route).copy()
    exec(src.replace('<= 8','<= 151'),env)
    attachment_check.replay=env['replay']
    paths=sorted(old.keys()|new.keys())
    rng=Random(517)
    for _ in range(4):
        yes,free=rng.choice(cubes)
        x=physical(rep,yes|{i for i in sorted(free) if rng.randrange(2)})
        plan=[[paths.index(p) for i,p in enumerate(flags) if (x>>i&1)==b] for b in [1,0]]
        ans=attachment_check.check(old,new,dict(refs=REFS,batches=[r for r in plan if r],fragments={}))
        assert ans['paths']==151
        w.charge('independent',ans['work']['bytes'])

def main():
    w=Work()
    old,new=map(read_snapshot,REFS)
    flags,A=raw(old,new,w)
    B=projected(old,new,flags,w)
    assert len(flags)==151
    rep,C=quotient(set(range(1,152)),A,w)
    from fixed517 import stable as checked
    assert checked(set(rep),A,Work())==(rep,C)
    print('clauses',len(A),len(B),len(set(A)^set(B)),len(C),sorted(Counter(map(len,C)).items()))
    print('scc',len(set(rep.values())),sorted(Counter(Counter(rep.values()).values()).items()))
    cubes=partition(set(rep.values()),C,w)
    total=sum(1<<len(free) for _,free in cubes)
    print('cubes',len(cubes),sorted(Counter(len(free) for _,free in cubes).items()),total,log2(total))
    check=bdd(rep,A,B,C)
    print('bdd',check)
    assert check[0]==total
    direct(old,new,flags,rep,cubes,w)
    paths,pairs,stable,v=recover()
    assert paths==flags
    u=Work()
    free_sets=Counter(free for _,free in cubes)
    peak=all_peak=rows=0
    for m in models(pairs,stable,v,u):
        masks=Counter(frozenset(rep[b.bit_length()] for b in bits(a)) for col in m.details for _,a,_,_ in col)
        support=set().union(*masks)
        for free,h in free_sets.items():
            all_peak=max(all_peak,len(support&free))
            w.charge('projections',len(masks))
            for s,f in masks.items():
                k=len(s&free)
                peak=max(k,peak)
                rows+=h*f*(1<<k)
    print('scope',peak,all_peak,rows,'unique free sets',len(free_sets))
    print('work',dict(w),dict(u))
if __name__=='__main__':main()
