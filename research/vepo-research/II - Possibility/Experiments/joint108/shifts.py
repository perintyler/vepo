from signatures import *
from random import Random

def shifts(D):
    s=D
    while True:
        yield s
        if not s:break
        s=(s-1)&D

def solve(t,H,C,U,x,w):
    need=x^t.fill(x,H)
    for z in shifts(C&~U):
        w['candidates']+=1
        assert w['candidates']<=2000000
        mask=U&~revealed(t.d,t.primary_reads,x^z)
        desired=need^t.fill(z,H)
        piv={}
        for b in bits(mask):
            row=t.forms.get(b,0)&H&~(U|C)
            rhs=bool(b&desired)
            while row:
                w['steps']+=1
                assert w['steps']<=2000000
                a=row&-row
                if a not in piv:
                    piv[a]=(row,rhs)
                    break
                v,j=piv[a]
                row^=v
                rhs^=j
            else:
                if rhs:break
        else:
            d=z
            for a,(row,rhs) in sorted(piv.items(),reverse=True):
                if (d&row).bit_count()%2!=rhs:d^=a
            return d
    return None

def setup(t):
    H=sum(digit(i) for i,v in enumerate(t.primary_reads,1) if v==1)
    C=union(t.d.supports[v] for v in t.primary_reads)
    assert not C&~H and not t.cells
    return H,C

def example(t,x,w):
    H,C=setup(t)
    y=t.anchor(t.route(b'main',x))
    m=direct(t,t.g,t.m,x)
    active=[v for v in m if v&(x^y)]
    U=union(active)
    d=solve(t,H,C,U,x,w)
    w['examples']+=1
    if d is not None:
        a=t.anchor(t.route(b'main',x^d))
        assert not (a^x)&U
        return
    assert (H&~U).bit_count()<=16
    for q in shifts(H&~U):
        w['brute']+=1
        assert w['brute']<=1000000
        a=t.anchor(t.route(b'main',x^q))
        assert (a^x)&U
    return x,y,len(active),U,labels(H&~U)

def inputs(t):
    U=(1<<t.d.n)-1
    rng=Random(10702)
    for x in [0,U]+[rng.getrandbits(t.d.n) for _ in range(94)]:
        y=t.anchor(t.route(b'main',x))
        yield y^(U^revealed(t.d,t.primary_reads,y))
    rng=Random(10701)
    yield from [t.witness,0,U]+[rng.getrandbits(t.d.n) for j in range(93)]

if __name__=='__main__':
    t=Groups('513')
    w=Counter()
    for x in inputs(t):
        if t.d.visits>=7500000:break
        result=example(t,x,w)
        if result:
            print('conflict',result)
            break
    print(w,t.d.visits)
