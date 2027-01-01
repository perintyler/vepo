from select504 import *
rng=random.Random(504)
w=Work()
for _ in range(300):
    out={i:(rng.randrange(-3,4),{b:rng.choice([-2,-1,1,2]) for b in bits(7)}) for i in range(3)}
    f,a,p,e=observe(out,w)
    costs=[[sum(c+sum(v for b,v in row.items() if b&x) for i,(c,row) in out.items() if lab>>i&1)
            for lab in range(8)] for x in range(8)]
    perfect=sum(map(min,costs))
    best=min(m.bit_count() for m in range(1,256) if sum(min(z[j] for j in range(8) if m>>j&1) for z in costs)==perfect)
    assert a.bit_count()==best
    for k,(v,s,g) in enumerate(f):
        def total(mask):
            return sum(min(sum(costs[x][j] for x in range(8) if x&mask==y) for j in range(8)) for y in subsets(mask))
        assert total(s)==perfect+v*8==min(total(m) for m in range(8) if m.bit_count()==k)
assert [r[0] for r in observe({0:(3,{1:-2,2:-2})},w)[0]]==[Fraction(1,4),Fraction(1,4),0]
print('300 exhaustive, complementarity control')
