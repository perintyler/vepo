from controls506 import *
from itertools import product
rng=random.Random(506)
P=Pack(3,16)
def pack(v):return sum(x<<(16*i) for i,x in enumerate(v))
for _ in range(1000):
    a,b=([rng.choice([0,P.low,rng.randrange(P.low)]) for _ in range(7)] for j in range(2))
    assert P.unpack(P.minimum(pack(a),pack(b)))==list(map(min,a,b))
W=list(map(bytes,product(b'abc',repeat=3)))
w=Work()
for _ in range(125):
    keys=rng.sample(W,6)
    p=[({s for s in keys if rng.randrange(3)==0},{s for s in keys if rng.randrange(3)==0}) for _ in range(3)]
    v={s:{0:6,1:rng.randrange(-2,3),2:rng.randrange(-2,3),4:rng.randrange(-2,3)} for s in rng.sample(W,9)}
    base=scalar(p,set(),v)[0]
    for t,m in models(p,set(),v,w):
        g=graph(t,m,w)
        z,rows=vector(t,m,g,v,P,3,w)
        for i in range(3):
            vals=gain(p,set(),v,i,base)[0][3]
            assert vals==[Fraction(2*r[0]-r[2*i+1]-r[2*i+2],32) for r in rows]
print('1000 lane extremes and 125 three-flag families')
