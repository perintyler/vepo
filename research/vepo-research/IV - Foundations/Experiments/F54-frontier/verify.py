from collections import Counter
from itertools import product
from fractions import Fraction
from math import comb
from random import Random
from frontier import waves,Trace,Probe,_histories,_texts,_ANY
if not __debug__:raise RuntimeError
ev=Counter(reserve=16000)
def tick(key,n=1):
    if ev.total()+n>190000:raise RuntimeError(ev)
    ev[key]+=n

def oracle(p):
    w=p.text
    bits=[]
    if w:
        i=0
        for step in range(2+len(w)):
            mask=sum(1<<v for v in range(3) if (v+step+i)%3!=1)
            yes=bool(mask>>w[i]&1)
            bits.append((i,mask,yes))
            i=(i+1+yes)%len(w)
            if not yes and step>1:break
    return Trace(tuple(bits),sum(r for _,_,r in bits))
def check(sites,n,rng):
    tick("world")
    raw=[]
    for js in product(*(range(len(m)) for m in sites)):
        tick("choice")
        w=b"".join(m[j] for m,j in zip(sites,js))
        if len(w)==n:raw.append(Probe(js,w))
    g=_histories(sites,n)
    t=_texts(g,500)
    texts={p.text for p in raw}
    target={oracle(p) for p in raw}
    seen=0
    for H,limit in ((g,None),(t,500)):
        E=sum(map(len,H.out))
        tick("graph",E)
        masks=[_ANY]*n
        cnt=H.counts(masks)
        tick("rank",cnt[0])
        got=[H.select(masks,cnt,i) for i in range(cnt[0])]
        if H is g:assert Counter(got)==Counter(raw)
        else:assert len(got)==len(texts) and {p.text for p in got}==texts
        for w in target:
            actual=H.siblings(w.tests,0)
            expected={next(j for j,(a,b) in enumerate(zip(w.tests,u.tests)) if a!=b) for u in target if u!=w}
            tick("arc pass",3*E)
            assert set(actual)==expected
        def observe(probes):
            tick("call",len(probes))
            assert all(p in raw for p in probes)
            return tuple(map(oracle,probes))
        replies=[p.trace for wave in waves(sites,n,observe,rng.randrange,text_limit=limit) for p in wave]
        assert len(replies)==len(target) and set(replies)==target
        seen+=len(replies)
    return len(raw),len(texts),seen//2
catalog=[(b"",b"\0"),(b"\1",b"\1\2"),(b"",b""),(b"\0",b"\1",b"\1"),(b"\2\0",b"\0",b"\2")]
rng=Random(54)
stats=[]
for i in range(350):
    sites=[rng.choice(catalog) for _ in range(rng.randrange(5))]
    stats.append(check(sites,rng.randrange(6),rng))
print("tiny",list(map(sum,zip(*stats))),sum(not a for a,b,c in stats),ev,ev.total(),flush=True)

def path_expected(masses):
    total=0
    result=Fraction()
    for x in masses:
        total+=x
        result+=Fraction(x,total)
    return result

for n in (4,8,16,32,64,128,256):
    laws=[[comb(p,j)*comb(n,j) for j in range(n+1)] for p in (n,n*n)]+[[1]*(n+1)]
    tick("mass",3*(n+1))
    print("terminal",n,[round(float(path_expected(m)),5) for m in laws],flush=True)

for n in (4,8,16):
    sites=[(b"a",b"aa")]*n+[(b"b",)]+[(b"a",b"aa")]*n
    L=3*n+1
    g=_histories(sites,L)
    t=_texts(g,20000)
    for H in (g,t):
        tick("marker graph",sum(map(len,H.out)))
        counts=[]
        for j in range(n+1):
            masks=[_ANY]*L
            masks[n+j]=1<<98
            counts.append(H.counts(masks)[0])
            tick("marker masks")
        assert counts==([comb(n,i)**2 for i in range(n+1)] if H is g else [1]*(n+1))
    def combtest(probes):
        out=[]
        for p in probes:
            trace=[]
            for i in range(2*n,n,-1):
                trace.append((i,1<<98,p.text[i]==98))
                if trace[-1][-1]:break
            out.append(Trace(tuple(trace),p.text.index(98)-n))
        return out
    results=[]
    for limit in (None,20000):
        w=list(waves(sites,L,combtest,rng.randrange,text_limit=limit))
        assert sorted(p.trace.label for batch in w for p in batch)==list(range(n+1))
        tick("marker call",n+1)
        results.append(list(map(len,w)))
    print("wave",n,len(g.out),len(t.out),results)
print(ev,ev.total())

