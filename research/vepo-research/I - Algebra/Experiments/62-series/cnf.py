from itertools import product,combinations
from series import *
from trace_product import factor_counts

def graph(n,clauses):
    T=[]
    start={}
    end={}
    for clause,tail in [((),0),((),3)]+[(e,j) for e in clauses for j in (1,2)]:
        m=len(T)
        start[m]=1
        for i in range(n):
            T.append([(x,m+i+1,1) for x in (0,1) if (i,x) not in clause])
        for i in range(tail):
            T.append([(0,len(T)+1,1)])
        end[len(T)]=1
        T.append([])
    return T,start,end

def trial(n,clauses,c):
    A=graph(n,clauses)
    B={0:1,1:1}
    S={}
    sat=False
    for x in product((0,1),repeat=n):
        failed=sum(not any(x[i]==v for i,v in e) for e in clauses)
        sat |= not failed
        for j,v in enumerate((1,failed,failed,1)):
            w=x+(0,)*j
            assert value(A,w,c)==v
            if v:
                S[w]=v
    assert (factor_counts(S,B) is None)==sat
    pair=recover(A,B,c)
    if pair:
        P,Q=pair
        assert product_check(A,P,Q,c) is None
        for x in product((0,1),repeat=n):
            z=x+(0,)
            assert value(P,z,c)==S.get(z,0)-1
        c['hidden']+=sat
    else:
        assert sat
    c.update(tests=1,sat=int(sat),unsat=int(not sat))

c=Counter()
clauses=[tuple((i,x) for i,x in enumerate(w) if x!=2) for w in product(range(3),repeat=2)]
for k in range(5):
    for F in combinations(clauses,k):
        trial(2,F,c)
print(c)
