from blind522 import *
from itertools import combinations

def partition(clauses):
    P=sum(b for b in set(clauses) if b.bit_count()==1)
    Q=reduce(or_,clauses)&~P
    assert set(clauses)==set(bits(P))|{a|b for a,b in combinations(bits(Q),2)}
    return P,Q

def common(out,s):
    return [b for b in bits(s) if all(not (m&b) and bool(b&x)==(i in (1,3)) for i in range(1,5) for x,m in out[i][2])]

def main():
    a,out=data()
    u,w=Work(),Work()
    _,_,s,W=minimum(a,out,u)
    P,Q=partition([d for _,d,_ in W])
    print(P.bit_count(),Q.bit_count(),len(W),dict(u))
    assert (P.bit_count(),Q.bit_count())==(8,7)
    for b in bits(Q):
        s=P|(Q^b)
        R=patterns(planes(a,out,s,w),s,w)
        print('omit',b.bit_length()-1,len(R),Counter(prod(m.bit_count() for m in r) for r in R))
        D=[r for r in R if all(m.bit_count()==1 for m in r)]
        assert len(D)==20 and all(r[1]==r[3] and r[2]==r[4] and len(set(r[5:]))==1 for r in D)
        assert all(any(all(k&m for k,m in zip(q,r)) for q in D) for r in R)
        B=common(out,a&~s)
        assert B==[1<<15]
        for r in D:
            for flag in (0,1):
                msg=r[0],r[2-flag],r[5]
                for i,k in enumerate(r):
                    if 1<=i<=4 and i%2!=flag:continue
                    assert k==msg[0 if i==0 else 1 if i<=4 else 2]
    print('split',B,dict(w))
if __name__=='__main__':main()
