from rechain import chain
from routefamily import relax,families,prune,contains
from consider import insert,generators
from progress import _bits
from flexible import layers
from itertools import product,permutations,combinations
cases=candidates=wins=calls=0
def test(d,t,seq):
    global candidates,cases,wins,calls
    r=chain(d,t,seq)
    z=relax(d,t,seq)
    rows,_=families(d,t,seq,r,100000)
    front={d:()}
    for row in rows:
        nxt={}
        for q in front:
            for path in row:prune(nxt,insert(q,path),())
        front=nxt
    literal={}
    options=[e for e in combinations(seq,2) if t[e[0]]==t[e[1]] and not d[e[1]]>>e[0]&1]
    best=adj=(999,999)
    for w in range(1<<len(options)):
        candidates+=1
        assert candidates<=1000000
        pairs=[options[i] for i in _bits(w)]
        q=insert(d,pairs)
        if set(r.foreign)!={(i,j) for i,j in generators(q) if t[i]!=t[j]}:continue
        assert any(contains(q,c) for c in front)
        if not any(all(not a&~b for a,b in zip(c,q)) for c in literal):
            literal={c:() for c in literal if any(a&~b for a,b in zip(q,c))}
            literal[q]=()
        score=(len(layers(q,[])),sum((x^y).bit_count() for x,y in zip(q,d)))
        best=min(best,score)
        if set(pairs)<=set(r.local):adj=min(adj,score)
    assert set(literal)==set(front)
    assert z.exact and best==(z.height,z.loss)
    assert set(r.foreign)=={(i,j) for i,j in generators(z.order) if t[i]!=t[j]}
    cases+=1
    wins+=best<adj
    calls+=z.states
for n in range(1,5):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        for seq in permutations(range(n)):
            if any(seq.index(i)>seq.index(j) for j in seq for i in _bits(d[j])):continue
            for t in product(range(n),repeat=n):
                if any(v>1+max(t[:j],default=-1) for j,v in enumerate(t)):continue
                test(d,t,seq)
    print(n,cases,candidates,wins,calls)
from random import Random
rng=Random(233)
for n in (5,6,7,8):
    for _ in range(100):
        d=insert(tuple(1<<j for j in range(n)),[e for e in combinations(range(n),2) if rng.random()<0.28])
        t=[rng.randrange(3) for j in range(n)]
        if any(t.count(v)>5 for v in t):continue
        test(d,t,range(n))
    print(n,cases,candidates,wins,calls)
from test_routefamily import parallel
for k in range(1,9):
    args=parallel(k)
    rows,visits=families(*args,chain(*args),100000)
    assert list(map(len,rows))==[2**k]
    print(k,len(rows[0]),visits)
