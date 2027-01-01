from itertools import product,combinations
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def valid(v):
    for i in range(1,len(v)):
        seen=set()
        while i:
            if i in seen:return False
            seen.add(i)
            i=v[i]
    return True

for m in range(1,4):
    # order r,a,p1..pm,q1..qm, sink index 0
    P=list(range(3,m+3))
    Q=list(range(3+m,3+2*m))
    old=[0,0,1]+[2]*m+P
    base=[0,2,Q[0]]+Q+Q[1:]+[0]
    charge(m*3**(m+2)*4**m)
    for j in range(m):
        new=base[:]
        new[([2]+Q)[j]]=P[j]
        assert valid(new)
        def works(h):
            for t in range(1,4):
                opts=[]
                for x,y,s in zip(old[1:],new[1:],h):
                    if s:opts.append((x,y) if s==t else ((x,) if s>t else (y,)))
                    else:opts.append([(x,0),(0,),(0,y)][t-1])
                if not all(valid((0,)+z) for z in product(*opts)):return False
            return True
        sets=set()
        for h in product(*[range(0 if i in P else 1,4) for i in range(1,len(old))]):
            if works(h):sets.add(tuple(i for i in P if h[i-1]==0))
        assert len(sets)==2**(m-1) and all(P[j] in S for S in sets)
    print('schedules',m,len(sets))

cases=0
for m in range(1,8):
    for k in range(1,m+1):
        for q in range(m-k+1):
            # Each message specifies a negative transcript probe set and
            # a fallback list. Optimal messages can use disjoint choices within.
            own={sum(1<<i for i in A) for A in combinations(range(m),k+q)}
            S={0}
            for M in range(1,4):
                charge(len(S)*len(own))
                S={a|b for a in S for b in own}
                assert max(s.bit_count() for s in S)==min(m,M*(k+q))
                cases+=1
print('coverage',cases)
print('units with replay',2*units)
