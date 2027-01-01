from collections import Counter
from itertools import combinations,product
from random import Random
from stride import hull,supports


def check(menus,stats):
    oracle={}
    for parts in product(*menus):
        w=b''.join(parts)
        row=oracle.setdefault(len(w),[0]*len(w))
        for i,b in enumerate(w):
            row[i]|=1<<b
        stats['choices']+=1
    for L in range(max(oracle,default=0)+2):
        assert hull(menus,L,stats)==oracle.get(L),(menus,L)
        stats['lengths']+=1
    stats['menus']+=1


def verify_support(menus,stats):
    D=max(map(max,menus))
    exact={0}
    tables=supports(menus,D)
    for i,menu in enumerate(menus,1):
        exact={x+e for x in exact for e in menu}
        t=tables[i]
        reconstructed=set(t.small) if not t.d else {v for a,b in t.bands.values() for v in range(a,b+1,t.d)}
        assert exact==reconstructed
        stats['prefixes']+=1
        stats['compressed']+=bool(t.d)


def direct(menus,n):
    # Integer bitsets, with a separate length suffix DP.
    suffix=[1]
    for m in reversed(menus):
        s=0
        for word in m:
            s|=suffix[-1]<<len(word)
        suffix.append(s)
    if not suffix[-1]>>n&1:
        return None
    pos=1
    masks=[0]*n
    for i,m in enumerate(menus):
        nxt=0
        for w in m:
            nxt|=pos<<len(w)
            for t in range(n-len(w)+1):
                if pos>>t&1 and suffix[-i-2]>>(n-len(w)-t)&1:
                    for j,c in enumerate(w,t):
                        masks[j]|=1<<c
        pos=nxt
    return masks


def main():
    stats=Counter()
    atoms=(b'',b'0',b'1',b'01',b'111')
    alphabet=[*combinations(atoms,2), (b'',b''),(b'10',)]
    for k in range(4):
        for menus in product(alphabet,repeat=k):
            check(menus,stats)
    rng=Random(401)
    for _ in range(200):
        menus=[tuple(rng.choice(atoms) for _ in range(2)) for _ in range(8)]
        check(menus,stats)
    for _ in range(120):
        D=rng.randint(1,9)
        menus=[]
        for i in range(60):
            d=rng.choice([D,1,rng.randint(0,D)])
            menus.append({0,d}|{x for x in range(d) if rng.randrange(4)==0})
        verify_support(menus,stats)
        words=[[bytes([rng.randrange(3)])*e for e in sorted(m)] for m in menus]
        L=sum(map(max,menus))//2
        assert hull(words,L,stats)==direct(words,L)
    assert stats['menus']<30000 and stats['choices']<1000000
    print(dict(stats))
    for a,b in [(2,2),(2,3),(4,5)]:
        words=[[b'',b'a'*a]]*120+[[b'',b'b'*b]]*120
        n=60*(a+b)
        c=Counter()
        ans=hull(words,n,c)
        assert ans==direct(words,n)
        print(a,b,n,dict(c),sum(mask.bit_count()==1 for mask in ans))


if __name__=='__main__':
    main()
