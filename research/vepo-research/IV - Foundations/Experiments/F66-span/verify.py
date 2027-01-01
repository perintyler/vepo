from itertools import combinations,product
from fractions import Fraction as Q

checked=0
def graph(m):
    edges=list(combinations(range(m),2))
    def clique(a):
        return sum(1<<j for j,(i,k) in enumerate(edges) if a>>i&1 and a>>k&1)
    K=clique(2**m-1)
    S={a:clique(a) for a in range(2**m-1) if a.bit_count()>=2}
    D=set()
    for a in product(range(3),repeat=m):
        z=sum(1<<j for j,(i,k) in enumerate(edges) if {a[i],a[k]}=={1,2})
        if z:D.add(z)
    return K,S,D

def seen(K,D,A=0,B=0):
    global checked
    checked+=len(D)
    assert checked<=120000
    parts=[K&~(A|B),A&~B,B&~A,A&B]
    assert parts[0]
    for d in D:
        if any(p&d not in (0,p) for p in parts): continue
        v=[int(bool(p&d)) for p in parts]
        c=v[0]
        x=v[1]-c if parts[1] else 0
        y=v[2]-c if parts[2] else 0
        if parts[3]:
            if not parts[1]: x=v[3]-c-y
            if not parts[2]: y=v[3]-c-x
            if c+x+y!=v[3]: continue
        yield c,x,y

def force(rows):
    # Return fixed equations on first reply t after eliminating last reply.
    fixed=[]
    other=None
    for c,x,y in rows:
        if not y: fixed.append((c,x))
        elif other is None: other=(c,x,y)
        else:
            a,b,z=other
            fixed.append((z*c-y*a,z*x-y*b))
    return fixed

def solve(rows):
    assert all(x or not c for c,x in rows)
    vals={Q(-c,x) for c,x in rows if x}
    assert len(vals)<=1
    return next(iter(vals),Q(0))
for m in range(3,6):
    K,S,D=graph(m)
    batches=0
    for q in range(m-2):
        for choices in combinations(S.values(),q):
            solve(force(seen(K,D,*choices)))
            batches+=1
    print("static",m,batches,len(D))
K,S,D=graph(6)
for i in range(2,6):
    A=S[(1<<i)-1]
    fixed=force(seen(K,D,A))
    for B in S.values():
        if A!=B: fixed+=force(seen(K,D,A,B))
    print("adaptive",i,len(S),len(D),solve(fixed))
print("biclique checks",checked)
