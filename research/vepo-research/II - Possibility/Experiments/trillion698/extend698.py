from index698 import *
def extend(p,x,doc,U,choices,Z):
    active,outputs=block(p,x,choices,U)
    V=set(doc['coordinates'])
    reserve=set(budget(p,choices).values())
    b={p.chunks[j][0] for j in set(doc['retained'])|Z}
    obs=set().union(*(choices[i][3] for i in U))|p.callers.keys()|{1338}
    inhibit=set(active)|set(outputs)|L|V
    frozen=set(inhibit)
    for j,q in p.obs.items():
        if j in obs or scope(q)&(inhibit|reserve):frozen.update(scope(q))
    readers=defaultdict(list)
    for j,q in p.obs.items():
        for i in scope(q)-frozen:
            if truth(x,{i},q):readers[i].append(j)
    avoid=defaultdict(list)
    w=Work()
    cases=[(x,active|{i:i for i in A|P},p.base)]
    for B in subsets(A):
        for M in [B,H]:
            for _,_,m in p.records:
                cases.append((toggle(x,B^M^m),outputs|{i:i for i in P},p.final))
    for z,f,rows in cases:
        for q in rows:
            w.charge('filter',len(q))
            free={abs(t) for t in q if abs(t) in readers}
            if not free:continue
            edge={abs(t) for t in q if abs(t) in free and holds(z,t)}
            if not edge or mapped(z,f,tuple(t for t in q if abs(t) not in edge)) is None:continue
            for i in edge:avoid[i].append(edge)
    T={}
    for i in sorted(readers,key=lambda k:(len(avoid[k]),k)):
        if i in frozen or any(e-{i}<=T.keys() for e in avoid[i]):continue
        for j in readers[i]:
            if scope(p.obs[j]).isdisjoint(T):
                T[i]=j
                frozen.update(scope(p.obs[j]))
                break
    print('passive',len(T),dict(w))
    for i,j in T.items():
        assert scope(p.obs[j]).isdisjoint(inhibit)
        assert {abs(t) for t in truth(x,T.keys(),p.obs[j])}=={i}
    validate(p,x,V|L,b,choices,U,set(T))
    verify(p,x,doc,U,choices,Z,set(T))
    print('counts',1<<(43+len(T)),12416<<len(T),8192<<len(T))
    return T
if __name__=='__main__':
    args=join()
    verify(*args)
    extend(*args)
