from fresh662 import *
def pack(target,H,k):
    groups=defaultdict(set)
    for j in H:groups[target.group[j]].add(j)
    sets={r:set().union(*(groups[b] for b in r)) for r in target.edges}
    while sets:
        rows=[]
        dom=set()
        while sets and len(rows)<k:
            row=min(sets,key=lambda r:(-len(dom&sets[r]),len(sets[r]-dom),r))
            dom.update(sets.pop(row))
            rows.append(row)
        yield SimpleNamespace(group=target.group,edges=rows),{j:H[j] for j in sorted(dom)}
def split(p,V,B,T,D,k):
    w=Work()
    full=Projection(V,sorted(B|T),D)
    weak=Projection(V,sorted(B),D)
    target,H=subsets(full,weak,D,w)
    out=set()
    cost=Counter()
    for i,(M,R) in enumerate(pack(target,H,k)):
        assert i<64
        u=Work()
        try:
            g,E=joint(V,B,R,sorted(T),u)
            tests=requirements(M,g,E,u)
            C=cuts(tests,u)
            assert all(C)
        except (AssertionError,OverflowError,ValueError) as exc:
            print('unknown',p,k,i,len(R),repr(exc),dict(u))
            return False
        cost.update(u)
        print('piece',p,k,i,len(R),len(E),len(C),u['forward'],u['pairs'])
        out.update(C)
    final=minimize(out,w)
    print('sum',p,k,len(final),len(set().union(*final)),dict(cost),dict(w))
    print("result",json.dumps([p,sorted(map(sorted,final))]))
    return True
if __name__=='__main__':
    for args in trials():
        if args[0][0]==16:
            if not split(*args,16):split(*args,4)
