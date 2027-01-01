from retain import *
from bisect import bisect_right

def online(seq,w,k,b):
    bag=[]
    owned=set()
    out=[]
    for x in seq:
        if x in owned:
            continue
        # Flat list for this demonstrator, O(k) per step.
        r=bisect_right(bag,w[x],key=lambda pair:pair[0])
        if r==k:
            continue
        room=b-sum(v for v,y in bag[:r])
        if w[x]<=room and (r<k-1 or len(bag)<k or bag[r][0]>room):
            out.append(x)
        if len(bag)==k:
            owned.remove(bag.pop()[1])
        bag.insert(r,(w[x],x))
        owned.add(x)
        assert len(bag)<=k
    return tuple(out)

def signature(word,cheap):
    counts=Counter()
    for x in word:
        counts[x]+=1
        if (x,counts[x]) in cheap:
            return x
    return None

def witness(a,b):
    n=0
    while n<len(a) and n<len(b) and a[n]==b[n]:
        n+=1
    cheap={(w[n],w[:n].count(w[n])+1) for w in [a,b] if n<len(w)}
    assert signature(a,cheap)!=signature(b,cheap)
from random import Random
rng=Random(519)
c=Counter()
for _ in range(2000):
    k=rng.randint(1,32)
    b=rng.randint(0,600)
    w=[rng.randint(0,b+1) for _ in range(128)]
    word=rng.choices(range(128),k=rng.randrange(1,301))
    z=online(word,w,k,b)
    assert z==normal(word,w,k,b)
    i=rng.randrange(len(word))
    assert z==online(online(word[:i],w,k,b)+online(word[i:],w,k,b),w,k,b)
    c['words']+=1
    c['touches']+=len(word)
    c['kept']+=len(z)
words=[w for i in range(6) for w in product(range(2),repeat=i)]
for a,b in combinations(words,2):
    witness(a,b)
    c['dynamic']+=1
print(c)
