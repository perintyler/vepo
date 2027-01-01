from itertools import product
import random
rng=random.Random(267)
sizes={2:1,4:4,6:64,8:120,10:48}
cap=sum(n*r*125 for n,r in sizes.items())
assert cap<=350000
count=0
for n,r in sizes.items():
    peak=0;movement=0
    for mask in rng.sample(range(2**(2*max(n-3,0))),r):
        E={(j-(3 if j>=3 and (mask>>(j-3))&1 else 1),j) for j in range(1,n)}
        E|={(i,i+(3 if i<n-3 and (mask>>(i+n-3))&1 else 1)) for i in range(n-1)}
        pred=[{a for a,b in E if b==j} for j in range(n)]
        child=[{b for a,b in E if a==j} for j in range(n)]
        dp={():()}
        for k in range(n):
            nxt={}
            peak=max(peak,len(dp))
            for last,path in dp.items():
                assert count<cap
                count+=1
                placed=set(path)
                # Explicit full history vs just the last three labels.
                brute={x for x in set(range(n))-placed if pred[x]<=placed and x%2==k%2
                       and all(b in placed or b==x or i>k-3 for i,a in enumerate(path) for b in child[a])}
                opts=({y for x in last for y in child[x]}-set(last)) if last else {0}
                opts={x for x in opts if pred[x]<=set(last) and x%2==k%2
                      and (len(last)<3 or child[last[0]]<=set(last)|{x})}
                assert opts==brute
                for x in opts:
                    movement=max(movement,abs(k-x))
                    assert abs(k-x)<=4
                    key=last[-2:]+(x,)
                    if key in nxt:assert set(nxt[key])==placed|{x}
                    nxt[key]=path+(x,)
            dp=nxt
            assert 0<len(dp)<=125
    print('size',n,'graphs',r,'peak',peak,'max',movement)
print('charged',count,'bound',cap)

# Alternating two-chain lower construction for w=5.
for L in [1,2,4,8,16,32]:
    cuts=set()
    for a in range(L+1):
        for b in range(L-a+1):
            early=[0]*a+[1]*b+[None]*(L-a-b)
            late=[0]*(L-a)+[1]*(L-b)+[None]*(a+b)
            word=['s']
            depth=[0,0]
            for j,d in enumerate(early+late):
                for label in range(2):
                    for t in range(2+2*(d==label)):
                        word.append((label,depth[label]))
                        depth[label]+=1
                if j==L-1:cuts.add(tuple(depth))
            word.append('t')
            assert depth==[8*L]*2
            for i in range(2):
                pos=[idx for idx,v in enumerate(word) if v in ('s','t') or v[0]==i]
                assert all(y-x in (1,3,5) for x,y in zip(pos,pos[1:]))
    assert len(cuts)==(L+1)*(L+2)//2
    print('span5',L,len(word),len(cuts))
