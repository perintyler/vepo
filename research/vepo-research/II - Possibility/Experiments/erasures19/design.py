from itertools import product
def partitions(n,a=()):
    if len(a)==n:
        yield a
        return
    for x in range(max(a,default=-1)+2):
        yield from partitions(n,a+(x,))
def condition(codes,groups):
    if not all(codes) or len(set(codes))!=len(codes): return False
    for i,erased in enumerate(codes):
        for k in set(groups):
            if any(j!=i and g==k for j,g in enumerate(groups)):
                if not any(c&~erased for c,g in zip(codes,groups) if g==k):
                    return False
    return True

visits=0
def direct(codes,groups,b):
    global visits
    table={}
    for missing in range(-1,len(codes)):
        for values in product((0,1),repeat=max(groups)+1):
            visits+=1
            assert visits<2000000
            label=tuple(None if j==missing else values[g] for j,g in enumerate(groups))
            answers=tuple(None if missing>=0 and codes[missing]>>i&1 else
                          tuple(label[j] for j,c in enumerate(codes) if c>>i&1) for i in range(b))
            if table.setdefault(answers,label)!=label: return False
    return True

designs=valid=0
for b in range(1,4):
    for n in range(1,5):
        for groups in partitions(n):
            for signatures in product(range(1<<b),repeat=n):
                pred=condition(signatures,groups)
                assert direct(signatures,groups,b)==pred
                designs+=1
                valid+=pred
print('designs valid worlds',designs,valid,visits)
assert not direct((1,2,3,4),(0,0,1,1),3)
for b in range(2,9):
    full=(1<<b)-1
    codes=[c for x in range(1,1<<(b-1)) for c in (x,full-x)]
    assert sorted(codes)==list(range(1,full))
    assert all(codes[j]|codes[j+1]==full for j in range(0,len(codes),2))
    print('capacity memberships',b,len(codes),sum(c.bit_count() for c in codes))
g=b'package p\nvar G=1\n'
h=g.replace(b'G',b'H')
assert g.replace(b'G',b'H')==h.replace(b'G',b'H') and (b'G' in g)!=(b'G' in h)
print('Go letter class cannot answer literal G')
