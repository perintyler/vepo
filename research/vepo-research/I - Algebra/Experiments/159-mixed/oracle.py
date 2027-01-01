from collections import Counter,deque
from itertools import product
from guards import *
from mixed import minimum
from realize import realize
from events import minimum as known
from routing import minimum as routed
A=Leaf(7,b'one')
B=Leaf(8,b'two')
c=Counter()
# Each coordinate is absent, mandatory exact, distinct required unknown
# or the joint pair (absent, fresh value) for an optional input.
for n,colors,visible in [(1,(A,B),3),(2,(A,),5),(2,(A,B),4)]:
    roots=(b'a',b'b')[:n]
    paths=tuple(r+s for r in roots for s in (b'',b'/x',b'/y'))
    N=range(len(paths))
    conflict=[[j for j,q in enumerate(paths) if p in prefixes(q) or q in prefixes(p)] for p in paths]
    bit=[1<<roots.index(p) if p in roots else 0 for p in paths]
    def legal(s):
        return all(not v or not any(s[j] for j in conflict[i]) for i,v in enumerate(s))
    rows=[s+(None,)*(len(paths)-visible) for s in product([None,*colors,Guard.PRESENT,Guard.ANY],repeat=visible) if legal(s+(None,)*(len(paths)-visible))]
    for src in rows:
        start=tuple(Original(p) if v is Guard.PRESENT else v for p,v in zip(paths,src))
        q=deque([(start,0)])
        dist={(start,0):0}
        while q:
            s,m=q.popleft()
            def push(x,mask):
                c['edges']+=1
                k=tuple(x),mask
                if k not in dist:
                    dist[k]=dist[s,m]+1
                    q.append(k)
            for i,v in enumerate(s):
                mask=m|bit[i]
                if not any(s[j] for j in conflict[i]):
                    for color in colors:
                        t=list(s);t[i]=color
                        push(t,mask)
                if not v or v is Guard.ANY:continue
                t=list(s);t[i]=None
                push(t,mask)
                for j in N:
                    if j!=i and not t[j] and not any(t[k] for k in conflict[j]):
                        y=t.copy();y[j]=v
                        push(y,mask|bit[j])
        assert c['edges']<=3000000
        inputs=tuple((p,v) for p,v in zip(paths,src) if v)
        vs=[v for v in start if isinstance(v,Original)]
        for t in product([None,*colors,*vs],repeat=visible):
            if any(t.count(v)>1 for v in vs):continue
            t=t+(None,)*(len(paths)-visible)
            if not legal(t):continue
            plan=Plan(roots,inputs,tuple((p,v) for p,v in zip(paths,t) if v))
            z=minimum(plan,A)
            opt=dist.get((t,(1<<n)-1))
            assert opt==(None if z is None else len(z.atoms)),(plan,opt,z)
            c['targets']+=1
            if z is None:c['impossible']+=1;continue
            if all(isinstance(v,Leaf) for p,v in plan.inputs+plan.outputs):
                assert opt==len(known(plan,A).atoms)
                c['exact']+=1
            if len(vs)==len(plan.inputs)==len(plan.outputs) and all(v in t for v in vs):
                assert opt==len(routed(plan,A).atoms)
                c['pure']+=1
            if vs and Guard.ANY in src and any(v in t for v in vs):c['live_opt']+=1
            c['best']+=opt
            c['base']+=len(realize(plan))
    print(n,c,flush=True)
