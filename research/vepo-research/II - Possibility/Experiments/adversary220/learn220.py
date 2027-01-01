from oracle220 import *

def add(p,edges):
    assert p
    if all(r&~p for r in edges):
        edges.difference_update({r for r in edges if not p&~r})
        edges.add(p)

def local_edges(samples,J,edges,w):
    state={}
    for m,r in samples.items():
        w.charge("refine",1)
        i=J&m
        if i not in state:state[i]={r:m}
        elif r not in state[i]:
            state[i][r]=m
    start=len(edges)
    found=False
    for group in state.values():
        todo=-1
        for r in group:todo&=r
        if todo:continue
        found=True
        rest=dict(group)
        for r in list(group):
            check=-1
            for k in rest:
                if k!=r:check&=k
            if not check:del rest[r]
        h=next(iter(rest.values()))
        w.charge('refine',len(edges)+len(group)**2)
        add(union(m^h for m in rest.values()),edges)
    return found

def enrich(A,s,edges):
    # Include nearby outcome signatures. Use the original full winner sets.
    i=A.code(s)
    r=A.samples[i]
    extra=set(i|h for h in A.S)
    extra.update(A.code(s&~m)for m in A.labels if m&s)
    for j in sorted(extra):
        if j not in A.samples:A.samples[j]=A.winners(j)
        if not r&A.samples[j]:
            A.w.charge('add',len(edges)+1)
            add(i^j,edges)
    if len(A.samples)>100000:raise OverflowError('samples')

def learn(A,w):
    edges=set()
    for _ in range(150):
        while True:
            J=transversal(edges,w)
            if not local_edges(A.samples,J,edges,w):break
        print("try",J,J.bit_count(),len(edges),sum(r.bit_count()==1 for r in edges),len(A.samples),flush=True)
        out,trail=A.check(J)
        print('trail',len(trail),len(out or {}),flush=True)
        if out is not None:
            print("exact",J,J.bit_count(),w,flush=True)
            print("graph",json.dumps([sorted(edges),out],separators=(',',':')))
            return J,out
        for z,j,k,s in trail:enrich(A,s,edges)
    raise OverflowError('rounds')
if __name__=='__main__':
 for t,n,g,R,C in fixtures():
    if t!='513':continue
    w=Work()
    try:learn(Trial(n,g,R,w),w)
    except OverflowError as exc:print('stop',repr(exc),w)
