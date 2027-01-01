"""Encode SAT as redundancy of the identity among disjoint-swap permutations."""
from itertools import combinations,product


def gadget(clauses,q,k):
    assert q>=2 and k>=(4 if q==2 else q)
    # Force the designated anchors to encode the alphabet at a difference.
    moves=[]
    if q==2:
        moves.extend(((i,j),) for i in (0,1) for j in (2,3))
    else:
        moves.extend(((i,j),) for i,j in combinations(range(q),2))
    n=k
    def new():
        nonlocal n
        n+=1
        return n-1
    ids={x:new() for x in sorted({abs(y) for c in clauses for y in c})}
    for c in clauses:
        assert 1<=len(c)<=3 and len(set(map(abs,c)))==len(c)
    if q==2:
        def clause(items):
            index=[0,2]
            pairs=[]
            for v,neg in items:
                pairs.append((index[neg],v))
                index[neg]+=1
            assert index[0]<=2 and index[1]<=4
            moves.append(tuple(pairs))
        for c in clauses:
            terms=[(ids[abs(y)],int(y<0)) for y in c]
            if len(c)==3 and len({sign for _,sign in terms})==1:
                v=new()
                sign=terms[0][1]
                clause(terms[:2]+[(v,1-sign)])
                clause([(v,sign),terms[2]])
            else:
                clause(terms)
    else:
        cycle=[(0,1),(0,2),(1,2),(1,0),(2,0),(2,1)]
        def restrict(v,pair):
            for i in range(q):
                if i not in pair:
                    moves.append(((i,v),))
        for x in ids.values():
            restrict(x,cycle[0])
        for c in clauses:
            bad=[]
            for i,y in enumerate(c):
                v=ids[abs(y)]
                pair=cycle[0]
                for nxt in cycle[1:]:
                    if pair[int(y<0)]==i:
                        break
                    w=new()
                    restrict(w,nxt)
                    for bit in (0,1):
                        moves.append(((pair[bit],v),(nxt[1-bit],w)))
                    v,pair=w,nxt
                assert pair[int(y<0)]==i
                bad.append((i,v))
            moves.append(tuple(bad))
    # Every size-k test omitting any designated position gets an identity match.
    for i in range(k):
        for _ in range(k+1):
            moves.append(((i,new()),))
    identity=tuple(range(n))
    perms=[]
    for switches in moves:
        assert len(switches)<=3 and len(set().union(*switches))==2*len(switches)
        p=list(identity)
        for i,j in switches:
            p[i],p[j]=j,i
        perms.append(tuple(p))
    return identity,perms
