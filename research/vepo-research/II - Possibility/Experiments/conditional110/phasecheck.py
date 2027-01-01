from twins import *

def choose(t,M):
    d=t.d
    free,need,pair=calculate(t,M)
    hard=sum(b for b,v in pair.items() if not M or d.apply(v,d.literal(-b.bit_length())) or d.apply(v,d.literal(M.bit_length())))
    soft=sum(need)&~hard
    donors=iter(bits(free))
    personal={b:next(donors) for b in bits(hard)}
    common=next(donors)
    return soft,personal,common

def both(t,M,plan,x):
    soft,personal,common=plan
    def anchor(y):
        m=revealed(t.d,t.primary_reads,y)
        label=t.primary.read(t.primary.rank(y&m))
        fill=soft if label&common and (not M or label&M) else 0
        fill|=sum(b for b,r in personal.items() if r&label)
        return label|(fill&~m)
    y=x|M
    if M and not x&M:y|=common
    else:y^=common
    for b,r in personal.items():
        if bool(x&b)!=bool(y&r):y^=r
    return anchor(x),anchor(y)
def small():
    # Coordinates s,d,i,j,z. A reads s,d and additionally z if s.
    # B reads i and z if i. C reads j. z defaults to 0.
    for initial in [0,1]:
        bad=[]
        for x in range(32):
            def anchor(y):
                s=y&1
                a=bool(y&2) if s else initial
                return (y&3)|(a*12)|(y&16 if s else 0)
            rows={anchor(y) for y in range(32)}
            masks=[3|(16 if x&1 else 0),4|(16 if x&4 else 0),8]
            if not any(all(not (anchor(x)^x)&v or not (z^x)&v for v in masks) for z in rows):bad.append(x)
        print('old fill',initial,'bad',bad)
        assert (not bad)==(not initial)
if __name__=='__main__':
    small()
    for tag,i in zip(tags,[0,4,57,55]):
        t=Groups(tag)
        M=digit(i) if i else 0
        soft,pers,r=plan=choose(t,M)
        print(tag,labels(soft),{b.bit_length():a.bit_length() for b,a in pers.items()},r.bit_length())
        rng=Random(11001)
        inputs=[0,(1<<t.d.n)-1,t.witness]+[rng.getrandbits(t.d.n) for _ in range(29)]
        if tag=='604':inputs+=[18889465933677604111364]
        total=0
        for x in inputs:
            y,z=both(t,M,plan,x)
            for m in direct(t,t.g,t.m,x):
                if (x^y)&m:
                    total+=1
                    assert not (x^z)&m
        print(t.size,total,t.d.visits,len(t.d.nodes),len(t.d.ops))
