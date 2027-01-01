from math import ceil,log
from random import Random
ops=0
def step(n=1):
    global ops
    assert ops+n<=190000
    ops+=n
def sign(i,z):return 1-2*((i&z).bit_count()%2)
for k in range(1,8):
    n=1<<k
    for i in range(1,n):
        step(n)
        assert sum(sign(i,z) for z in range(n))==0
        for j in range(1,n):
            step()
            assert sum(sign(i,z)*sign(j,z) for z in range(n))==n*(i==j)
            assert sum((2+sign(i,z))*sign(j,z) for z in range(n))==n*(i==j)
print('moments',ops)
def play(b,seed):
    k=b.bit_length()
    rand=Random(seed)
    mark=rand.randrange(b*b)
    active=list(range(b*b))
    words=[]
    j=0
    trials=0
    while len(active)>1:
        v=1 if len(active)<=b else (len(active)+1)//2
        q=ceil(32*log(8*(j+1)*(j+2)*(1+len(active)/v)))
        def choose(inputs):
            scores={}
            for t in range(0,len(active),b):
                P=active[t:t+b]
                for _ in range(q):
                    step()
                    if inputs is None:
                        z=rand.randrange(1<<k)
                        if mark in P:
                            idx=P.index(mark)+1
                            if rand.randrange(2) and sign(idx,z)<0:
                                z^=idx&(-idx)
                        words.append(z)
                    else:z=next(inputs)
                    for a,i in enumerate(P,1):scores[i]=scores.get(i,0)+sign(a,z)
            return sorted(sorted(active,key=lambda i:-scores[i])[:v])
        before=len(words)
        new=choose(None)
        trials+=len(words)-before
        if v!=1:
            stream=iter(words[before:])
            assert choose(stream)==new and next(stream,None)==None
        else:del words[before:]
        active=new
        j+=1
    return mark==active[0],trials,k*len(words)
for b in (2,3,4,7,12,24,32):
    print(b,play(b,225+b),ops)
