from selector578 import *
from retention_proof import Certificate,assignment
from collections import defaultdict,deque
from source_ordinal import digest
pay=10000
def load():
    p,R,info,rules,C,alarms,J=info573()
    doc=json.loads(Path("research/possibility/retention_proof.json").read_text())
    assert digest([p.mapping,C,J])=="31529a3336f181e21de3d5e05cb4e44aa625df39bb410845a9db756592666f95"
    ix=Certificate(doc,p.a.source|p.a.gates.keys(),C,p.chunks,p.a.total,Work())
    return p,R,C,J,{j for j,*_ in rules},ix
def theory(p,C,ix):
    x=ix.reference
    assert max(x)<pay
    T,W,b=price(p)
    ref=x|{TRUE:True}
    paid={j for j,t in enumerate(T) if not all(satisfies(c,ref) for c in t)}
    A=x|{j+pay:j in paid for j in range(len(T))}|{TRUE:True}
    rows=C+[tuple(c)+(i+pay,) for i,t in enumerate(T) for c in t]
    assert all(satisfies(c,A) for c in rows)
    groups=[{i+pay for i in P} for L,D,P in linked([(D,P) for D,P in cores() if not D])]
    w=Work()
    Q=[P for D,P in cores() if not D]
    assert sum(W[i] for i in paid)==hit(Q,W,w)[0]==ix.loss-b
    assert set.union(*groups)>={i+pay for i in paid}
    return A,rows,groups
def deps(A,rows,groups):
    edges=[]
    for row in rows:
        if TRUE in row:continue
        heads={abs(i) for i in row if A[abs(i)]==(i>0)}
        tails=set(map(abs,row))-heads-{TRUE}
        assert heads
        if tails:edges.append((heads,tails))
    for group in groups:
        paid={j for j in group if A[j]}
        for i in group:
            if paid-{i}:edges.append(({i},paid-{i}))
    return edges
def fire(edges,seed,w):
    pending=[]
    watch=defaultdict(list)
    for k,(H,T) in enumerate(edges):
        pending.append(len(H))
        for i in H:watch[i].append(k)
        w.charge('links',len(H)+len(T))
    active=set(seed)
    queue=list(active)
    for j in queue:
        w.charge('work',len(watch[j]))
        for k in watch[j]:
            pending[k]-=1
            if pending[k]==0:
                new=edges[k][1]-active
                active.update(new)
                queue.extend(new)
    return active
def seed(p,D,A):
    return {abs(i) for j in D for i in p.chunks[j][2:4] if A[abs(i)]!=(i>0)}
def graph_stats(p,D,A,S,rows,w):
    fixed={j if A[j] else -j for j in A.keys()-S}
    R=[tuple(i for i in c if -i not in fixed) for c in rows if fixed.isdisjoint(c)]
    assert all(set(map(abs,c))<=S and c for c in R)
    G,B=components(S,R,[])
    order,h,_=min_fill(G,w)
    terms=[set(map(abs,p.chunks[j][2:4]))&S for j in D]
    scopes=[sum(bool(Q&t) for t in terms) for Q in B]
    return len(R),len(B),max(map(len,B),default=0),max(h,default=0),max(scopes,default=0),sum(1<<i for i in h).bit_length()
def cases(R,J,H):
    yield 'alarm',set(J)
    for side,r in zip(['old','new'],R):
        L={j for j,q in enumerate(r.target) if q}
        yield side+' disjoint',(L&H)-set(J)
        yield side+' callers',L&H
        yield side+' all',L
def main():
    p,R,C,J,H,ix=load()
    A,rows,groups=theory(p,C,ix)
    E=deps(A,rows,groups)
    graph=[({i},set(map(abs,row))-{TRUE}) for row in rows if TRUE not in row for i in map(abs,row) if i!=TRUE]
    w=Work()
    print('base',len(H),len(ix.reference),len(A)-1,len(rows),len(E),len(groups))
    for tag,D in cases(R,J,H):
        Z=seed(p,D,A)
        S=fire(E,Z,w)
        G=fire(graph,Z,w)
        V=S&ix.reference.keys()
        q=Work()
        print(tag,len(D),len(Z),len(G&ix.reference.keys()),len(V),len(S-V),graph_stats(p,D,A,S,rows,q),dict(q))
        if tag=='alarm':
            lib={k for B in ix.blocks for item in B[1:] for k in bits(item[3])}
            print('patch',len(lib),len(lib-S))
    print(dict(w))
if __name__=='__main__':main()
