from need import *
from random import Random

def assign(t,M):
    free,need,pair=calculate(t,M)
    if len(pair)+int(len(need)>len(pair))>free.bit_count():return None
    available=iter(bits(free))
    chosen={b:next(available) for b in sorted(pair)}
    shared=next(available) if len(need)>len(pair) else 0
    return chosen,sum(b for b in need if b not in chosen),shared

def two(t,M,assignment,x):
    chosen,isolated,shared=assignment
    def anchor(y):
        m=revealed(t.d,t.primary_reads,y)
        label=y&m
        k=t.primary.rank(label)
        assert t.primary.read(k)==label
        fill=sum(b for b,r in chosen.items() if r&y)
        if y&shared:fill|=isolated
        return label|(fill&~m)
    y=(x|M)^shared
    for b,r in chosen.items():
        if bool(x&b)!=bool(y&r):y^=r
    return anchor(x),anchor(y)

def test():
    for n in range(1,5):
        # Singleton payloads share one donor.
        for x in range(1<<(n+1)):
            rows=[0,(1<<(n+1))-1]
            assert all(any(not (x^y)&digit(i) for y in rows) for i in range(1,n+2))
    # Clique of size 2 plus an isolate forces all eight images.
    for subset in range(1,256):
        images=[v for v in range(8) if subset&(1<<v)]
        ok=all(any(all(not (x^y)&m or not (x^z)&m for m in [3,4]) for z in images)
               for y in images for x in range(8))
        assert ok==(subset==255)

if __name__=='__main__':
    test()
    for tag,i in zip(tags,[0,4,57,55]):
        t=Groups(tag)
        M=digit(i) if i else 0
        a=assign(t,M)
        if a is None:
            print(tag,'abstain')
            continue
        print(tag,{b.bit_length():r.bit_length() for b,r in a[0].items()},labels(a[1]),a[2].bit_length())
        rng=Random(10901)
        hits=Counter()
        for x in [0,(1<<t.d.n)-1,t.witness]+[rng.getrandbits(t.d.n) for _ in range(29)]:
            y,z=two(t,M,a,x)
            masks=direct(t,t.g,t.m,x)
            assert all(not (x^y)&m or not (x^z)&m for m in masks)
            hits['rescued']+=sum(bool((x^y)&m) for m in masks)
        print(t.size,hits,t.d.visits)
