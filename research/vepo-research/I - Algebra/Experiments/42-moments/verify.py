from itertools import product, combinations
from fractions import Fraction as F
from math import comb
from random import Random
from collections import Counter
from moments import rank, column, compose, matrix, reduce_support, witness

stats=Counter()


def routes(n,m,q):
    return list(product(range(-q,n),repeat=m))


def eval_on(row,x):
    return tuple(x[i] if i>=0 else ~i for i in row)


def projections(route,n,q,k):
    data={}
    for x in product(range(q),repeat=n):
        y=eval_on(route,x)
        for pos in combinations(range(len(y)),min(k,len(y))):
            data[x,pos,tuple(y[i] for i in pos)]=1
            stats['terms']+=1
    return data


def subrank(s,t,d):
    def cols():
        for col in product(range(-d,t),repeat=s):
            if set(range(t))<=set(col):
                yield {(eval_on(col,b),b):1 for b in product(range(d),repeat=t)}
    return rank(cols())


def size(n,m,q,k):
    d=q-1
    return sum(comb(m,s)*sum(comb(n,t)*subrank(s,t,d) for t in range(min(n,s)+1))
               for s in range(min(m,k)+1))


def dimensions():
    for n,m,q in [(0,2,3),(1,3,2),(1,4,3),(2,3,2),(2,3,3),(2,2,4),(3,2,3)]:
        words=routes(n,m,q)
        for k in range(1,m+1):
            r=size(n,m,q,k)
            actual=rank(projections(row,n,q,k) for row in words)
            pulled=rank(column(row,q,k) for row in words)
            assert r==actual==pulled,(n,m,q,k,r,actual,pulled)
            upper=sum(comb(m,s)*(n+q-1)**s for s in range(k+1))
            assert (r==upper)==(n==0 or q>k)
            if q==2:
                assert r==sum(comb(m,s)*sum(comb(n,j) for j in range(min(n,s)+1))
                              for s in range(k+1))
            if n==1:
                expected=sum(comb(m,s)*sum((-1)**(j+1)*comb(q,j)*(q-j)**s
                                           for j in range(1,q+1)) for s in range(k+1))
                assert expected==r
            print('rank',n,m,q,k,r,upper)


def measure(dist,x,event):
    total=F()
    for route,wt in dist.items():
        y=eval_on(route,x)
        if all(y[i]==c for i,c in event):
            total+=wt
    return total


def test():
    rng=Random(421)
    for _ in range(80):
        n=m=rng.randrange(1,4)
        q=rng.choice((2,3))
        k=rng.randrange(1,m+1)
        def draw():
            raw=Counter(rng.choices(routes(n,m,q),k=12))
            return {x:F(w,12) for x,w in raw.items()}
        left,right=draw(),draw()
        seq=Counter()
        for a,s in left.items():
            for b,t in right.items():
                seq[tuple(a[j] if j>=0 else j for j in b)]+=s*t
        x,y=matrix(left,q,k),matrix(right,q,k)
        assert compose(x,y)==matrix(seq,q,k)
        diff=witness(x,y,n,q)
        if diff:
            word,event,gap=diff
            assert measure(left,word,event)-measure(right,word,event)==gap!=0
            stats['witnesses']+=1
        for distribution in (left,seq):
            compact=reduce_support(distribution.items(),q,k)
            assert set(compact)<=set(distribution)
            assert all(v>0 for v in compact.values())
            assert matrix(compact,q,k)==matrix(distribution,q,k)
            for inp in product(range(q),repeat=n):
                for I in combinations(range(m),k):
                    def law(d):
                        out=Counter()
                        for row,w in d.items():
                            y=eval_on(row,inp)
                            out[tuple(y[i] for i in I)]+=w
                            stats['terms']+=1
                        return out
                    assert law(compact)==law(distribution)
            stats.update(dict(laws=1,before=len(distribution),after=len(compact)))
    for n,m,q,k in [(2,4,2,1),(2,4,2,2),(2,3,4,3),(1,3,3,3)]:
        rows=routes(n,m,q)
        dist={row:F(1,len(rows)) for row in rows}
        compact=reduce_support(dist.items(),q,k)
        assert matrix(compact,q,k)==matrix(dist,q,k)
        print('uniform',n,m,q,k,len(rows),len(compact),
              max(v.denominator.bit_length() for v in compact.values()))
    a={(-1,-1):F(1,2),(-2,-2):F(1,2)}
    b={(-1,-2):F(1,2),(-2,-1):F(1,2)}
    assert matrix(a,2,1)==matrix(b,2,1) and matrix(a,2,2)!=matrix(b,2,2)
    print(dict(stats))
    assert stats['terms']<3000000


if __name__=='__main__':
    dimensions()
    test()
