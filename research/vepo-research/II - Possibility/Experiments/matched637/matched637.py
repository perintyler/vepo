from formula636 import formulas
from caller_projection import Projection,refine
from caller_frontier import Frontier,tree_order
from nearest_policy import synthesize
from policy_graph import relation
from caller_decoder import Decoder
from order_blocks import Work
from collections import Counter,defaultdict
from source_ordinal import digest
from pathlib import Path
from random import Random
import json,gc

def sig(t,donors):
    return (t>0,*(abs(t) in row for row in donors))
def key(c):return tuple(sorted(c))
def scramble(C,A,M,seed):
    H=[list(c) for c in A]
    slots=[(i,j) for i,c in enumerate(H) for j,t in enumerate(c)]
    by=defaultdict(list)
    for i,j in slots:by[sig(H[i][j],M)].append((i,j))
    used=Counter(map(key,C+A))
    count=0
    if seed:
        rng=Random(seed)
        for _ in range(len(slots)*12):
            i,j=rng.choice(slots)
            k,l=rng.choice(by[sig(H[i][j],M)])
            if i==k or H[i][j]==H[k][l]:continue
            x,y=H[i].copy(),H[k].copy()
            x[j],y[l]=y[l],x[j]
            if any(len(set(map(abs,c)))!=len(c) for c in (x,y)):continue
            if key(x)==key(y) or used[key(x)] or used[key(y)]:continue
            used[key(H[i])]-=1
            used[key(H[k])]-=1
            used[key(x)]+=1
            used[key(y)]+=1
            H[i],H[k]=x,y
            count+=1
    B=list(map(tuple,H))
    assert Counter(t for c in A for t in c)==Counter(t for c in B for t in c)
    assert [[sig(t,M) for t in c] for c in A]==[[sig(t,M) for t in c] for c in B]
    assert all(any((abs(t) in z)==(t>0) for t in c) for c in C+B for z in M)
    assert Counter(map(key,C+B))==used
    assert all(used[key(c)]==1 for c in B)
    common=sum((Counter(map(key,A)) & Counter(map(key,B))).values())
    return B,count,len(A)-common

def trial(pair,V,C,A,D,M,seed):
    B,count,diff=scramble(C,A,M,seed)
    z=dict(pair=pair,seed=seed,accepted=count,changed=diff,added=len(A),hash=digest(B))
    def stage(name):
        z['stage']=name
        z[name]=Work()
        return z[name]
    try:
        z['stage']='source_project'
        x=Projection(V,C,D)
        z['source_project']=x.work
        z['stage']='target_project'
        y=Projection(V,C+B,D)
        z['target_project']=y.work
        z['stage']='refine'
        labels,W,F,G=refine(x,y)
        z.update(groups=len(W),left=len(F),right=len(G),shared_edges=len(set(F)&set(G)))
        O=tree_order(W,F+G,stage("ordering"))
        a=Frontier(O,F,stage('source'))
        z['N']=a.total
        b=Frontier(O,G,stage('target'))
        z['K']=b.total
        sol=synthesize(a,b,W,stage("synthesis"))
        graph,H=relation(a,b,W,sol,stage('verification'))
        del sol
        z.update(shared=H[0],distance=max(H),histogram=sorted(H.items()))
        z['stage']='decoder'
        d=Decoder(a,b,graph)
        z.update(decoder=d.work,advance=d.seed.bit_count(),depth=max(d.depths.values()))
        w=stage('probe')
        for pos in sorted({0,a.total//2,a.total-1}):
            s=a.select(pos)
            t=d.translate(s)
            assert a.rank(s)==pos and b.select(b.rank(t))==t
            for proj,v in [(x,s),(y,t)]:
                proj.witness({j for j in labels if labels[j]&v},w)
        z['stage']='verified'
    except OverflowError as exc:z['limit']=str(exc)
    return z
def expected():
    path=Path(__file__).parent.parent/'windows635'/'fixed.log'
    for line in path.read_text().splitlines():
        if line.startswith('front '):yield list(map(int,line.split()[1:]))
if __name__=='__main__':
    for params,control in zip(formulas(),expected(),strict=True):
        for seed in [0,63701,63702,63703]:
            gc.collect()
            z=trial(*params,seed)
            print(json.dumps(z,sort_keys=True))
            if not seed:
                assert z['stage']=='verified'
                assert [*z['pair'],z['groups'],z['N'],z['K'],z['shared'],z['distance'],sum(k*v for k,v in z['histogram']),z['advance'],z['depth'],z['synthesis']['pairs'],z['decoder']['gates']]==control
