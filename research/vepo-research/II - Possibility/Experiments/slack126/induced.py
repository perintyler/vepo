from small import *
def edge_masks(F):
    return set(a for k,m in F for a in ([m] if not k else (b|c for b,c in combinations(bits(m),2))))
def toll(d,F,x):
    return sum(max(0,-d[j]) for j in bits(x))+sum(w*(max(0,(m&x).bit_count()-1) if k else int(m&x==m)) for (k,m),w in F.items())
def unions(d,F,B,w):
    A=sorted(edge_masks(F))
    seen={0}
    todo=[0]
    while todo:
        u=todo.pop()
        w.add('arcs',len(A),30000000)
        for m in A:
            v=u|m
            if v in seen:continue
            w.add('scans',len(F)+v.bit_count(),40000000)
            if toll(d,F,v)<B:
                w.add('states',1,2000000)
                todo.append(v)
                seen.add(v)
    return seen
def check():
    for r in range(5):
        n=5+r
        count=sum(not any(i in p[:p.index(4)] for i in range(5,n)) and not any(i in p[:p.index(4)] and i+1 in p[:p.index(4)] for i in range(3)) for p in permutations(range(n)))
        assert count==sum(a*factorial(i)*factorial(4+r-i) for i,a in enumerate([1,4,3]))
        print(r,count)
if __name__=='__main__':
    check()
    for tag in ['021','615']:
        f,L,lo,x=data(tag)
        B,d,G,F=inspect(f,L,x)
        w=Limited()
        try:
            U=unions(d,F,B,w)
            print(tag,len(U),Counter(m.bit_count() for m in U),Counter(toll(d,F,m) for m in U),w)
        except OverflowError as e:print(tag,e,w)
