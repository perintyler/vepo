"""Exact F-response identities for activation sets encoded by bit masks."""
from functools import reduce, cache
from operator import or_
from fractions import Fraction
from itertools import product, combinations
from math import comb

def key(g, family):
    return reduce(or_, (t for t in family if t & g == t), 0)

def basis(family):
    return [t for t in family if key(t, (s for s in family if s != t)) != t]

def vector(g, family):
    return tuple(int(t & ~g == 0) for t in family)

def rank(rows):
    pivots = {}
    for row in rows:
        a = list(map(Fraction,row))
        for i in range(len(row)):
            if not a[i]:
                continue
            if i not in pivots:
                pivots[i] = [x/a[i] for x in a]
                break
            a = [x-a[i]*y for x,y in zip(a,pivots[i])]
    return len(pivots)

def subsets(f):
    for n in range(len(f)+1):
        yield from combinations(f,n)

def exhaustive():
    families = cells = batches = adaptive = states = joins = 0
    for n in range(4):
        for f in subsets(range(1<<n)):
            families += 1
            rows = {vector(g,f) for g in range(1<<n)}
            cells += len(f) << n
            keys = {key(g,f) for g in range(1<<n)}
            assert keys == {reduce(or_, s, 0) for s in subsets(f)}
            joins += 2**len(f)
            assert len(rows)==len(keys) and rank(rows)==len(f)
            for g in range(1<<n):
                assert vector(key(g,f),f)==vector(g,f)
            b = basis(f)
            for s in subsets(range(len(f))):
                batches += 1
                if len({tuple(r[i] for i in s) for r in rows})==len(rows):
                    assert [f[i] for i in s]==b
                    break
            @cache
            def best(possible):
                if len(possible)==1:
                    return 0
                costs = []
                for i in range(len(f)):
                    one = frozenset(r for r in possible if r[i])
                    if one and one!=possible:
                        costs.append(1+max(best(one),best(possible-one)))
                return min(costs)
            d = best(frozenset(rows))
            states += best.cache_info().currsize
            best.cache_clear()
            assert (len(rows)-1).bit_length()<=d<=len(b)
            adaptive += int(d<len(b))
    print('families cells unions batches decision-states adaptive-wins',families,cells,joins,batches,states,adaptive)

def joint():
    for name, choices in [('independent',list(product(range(2),repeat=2))),
                          ('diagonal',[(0,0),(1,1)]),
                          ('extra',[(0,0),(1,1),(1,0)]),
                          ('opposite',[(0,1),(1,0)])]:
        f = [y+2*v for y,v in choices]
        pairs, scalars = [], []
        for x,u in product(range(2), repeat=2):
            p = tuple(((1-y+x*y),int('00' not in '0'*u+'0'*v)) for y,v in choices)
            pairs.append(p)
            scalars.append(tuple(h*l for h,l in p))
            assert scalars[-1]==vector(x+2*(1-u),f)
        print(name,scalars,'rank',rank(scalars),'scalar',len(set(scalars)),'pair',len(set(pairs)))
        if name=='diagonal':
            assert scalars[0]!=scalars[2] and scalars[0]==scalars[3] and pairs[0]!=pairs[3]
    def guarded(x,u,y,v,available):
        if not available:
            return 'U'
        return (x or 1-y)*(1-u*v)
    assert [guarded(1,1,1,v,True) for v in (0,1)]==[1,0]
    assert guarded(1,1,1,0,False)=='U'
    print('same current marker, u=0, y=v=1', [guarded(x,0,1,1,True) for x in (0,1)])
    print('same tied x=u, y=v=1', [guarded(x,x,1,1,True) for x in (0,1)])
    print('same marginal x, u=1-x, y=v=1', [guarded(x,1-x,1,1,True) for x in (0,1)])

def path(n):
    # ending in zero, singleton run of ones, longer run of ones
    a,b,c = 1,0,0
    for _ in range(n):
        a,b,c = a+c,a,b+c
    return a+c

def stress():
    cells=0
    for n in range(1,13):
        f=[3<<i for i in range(n-1)]
        assert len({vector(g,f) for g in range(1<<n)})==path(n)
        cells += len(f)<<n
    print('path cells',cells,'state counts',[(n,path(n)) for n in (12,40,80,2000)])
    for n in range(2,11):
        z=1<<n
        k=n//2
        f=[1<<i for i in range(n)]+[z+j for j in range(z) if j.bit_count()==k]
        assert len(basis(f))==n+comb(n,k)
        keys=set()
        for g in range(2*z):
            a=sum(t for t in f[:n] if t&g)
            t=next((t for t in f[n:] if (t-z)&~a==0),None)
            candidate = a | (z if t and g&t==t else 0)
            keys.add(candidate)
            assert vector(g,f)==vector(candidate,f)
        cells += 4*z*len(f)
        assert len(keys)==z+sum(comb(n,i) for i in range(k,n+1))
        print('augmented',n,len(f),len(keys),(len(keys)-1).bit_length())
    print('stress cells',cells,'fixed at 40',40+comb(40,20),'adaptive',41)
    assert cells < 4_500_000
    f=[t for t in range(256) if t.bit_count()==4]
    assert len(basis(f))==70 and all(sum(vector(t,f))==1 for t in f)
    print('uniform fixed and adaptive',len(f))
if __name__=='__main__':
    joint()
    exhaustive()
    stress()
