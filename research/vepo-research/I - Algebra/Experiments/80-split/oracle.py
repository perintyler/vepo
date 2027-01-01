from collections import Counter
from random import Random
from itertools import product
from ribbon import compile_blob, encode, decode, render, _edges, _blocks
from split import _solve, _alignment
from once import _emit
C=Counter()
rng=Random(800)
def full(p):
    k=len(p)
    names=list(range(k))
    bits=[{i for i in names if m>>i&1} for m in range(1<<k)]
    rows=[_emit(p,s) for s in bits]
    w=Counter()
    opt=_solve(rows,names,Counter({x:1 for r in rows for x in r}),0,16,'complement',500000,10000,w)
    blob=compile_blob(p,work=C)
    assert all(render(blob,s)==bytes(r) for s,r in zip(bits,rows))
    assert len(blob)==8+w['cost'],(p,opt,w,blob)
    assert encode(decode(blob))==blob
    C.update(full=1,cells=w['cells'],expanded=w['expanded'])
for row in product([b'',b'a',b'b'],repeat=6):
    full([(i,row[2*i],row[2*i+1]) for i in range(3)])
for _ in range(1000):
    full([(i,*[bytes(rng.choices(b'ab',k=rng.randint(0,5))) for _ in range(2)]) for i in range(3)])
print(C,flush=True)
def dense(a,b,t):
    w={x:1 for x in a+b}
    opt=_alignment(a,b,w,0,t,False)[0][0][2]//2
    p,x,y,s=_edges(a,b)
    blocks,_=_blocks(x,y,t+1,200000,C)
    cost=len(p)+len(s)+len(x)+len(y)+t*bool(x or y)
    i=j=0
    for u,v,h,l in blocks:
        assert i<=u and j<=v and x[u:h]==y[v:l]
        cost-=h-u-t
        i,j=h,l
    assert cost==opt,(a,b,t,opt,cost)
    if t==16:
        blob=compile_blob([(4,a,b)])
        assert len(blob)==8+opt
        assert render(blob,())==a and render(blob,(4,))==b
    C.update(dense=1,dense_cells=(len(a)+1)*(len(b)+1))
words=[bytes(w) for n in range(6) for w in product(b'ab',repeat=n)]
for a,b in product(words,repeat=2):
    for t in (1,2,3):
        dense(a,b,t)
print(C,flush=True)
for _ in range(2000):
    def noise(n=8):
        return bytes(rng.choices(b'abc',k=rng.randint(0,n)))
    a,b=noise(),noise()
    for _ in range(rng.randint(1,3)):
        w=noise(38)
        a+=w+noise()
        b+=w+noise()
    dense(a,b,16)
print(C)
rows=[tuple(w) for w in [b'',b'abbba',b'baa',b'abababba']]
for prefix in ((),(97,)):
    W=Counter()
    opt=_solve([prefix+r for r in rows],[0,1],{97:1,98:1},0,16,'complement',500000,10000,W)
    print(prefix,W['cost'],opt)
