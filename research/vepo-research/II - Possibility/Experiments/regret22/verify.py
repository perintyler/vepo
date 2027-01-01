from real import *
import random
from closure import Work
n,r,e,seq=data()
m=Preferences(n,r,seq)
rng=random.Random(844)
ops=0
calls=0
for t in range(40):
    p=rng.getrandbits(n)
    g=[1 if p>>i&1 else -1 for i in range(n)]
    work=Work()
    score,mask=ranked(g,r,work=work)[0]
    assert (m.score(p),m.least(p))==(score,mask)
    ops+=work.arc_visits
    calls+=1
    for rule in list(e)+[(-46,7),(-54,46),(-58,7)]:
        a,b=rule
        work=Work()
        new,x=ranked(g,r+(rule,),work=work)[0]
        calls+=1
        ops+=work.arc_visits
        assert (x!=mask)==(bool(mask>>(-a-1)&1) and not mask>>(b-1)&1)
        up=sum(1<<(seq[k]-1) for k in range(n) if m._up[seq.index(b)]>>k&1)
        down=sum(1<<(seq[k]-1) for k in range(n) if m._down[seq.index(-a)]>>k&1)
        assert new==max(m.score(p&~down),m.score(p|up)-2*(up&~p).bit_count())
print('flow solves',calls,'residual visits',ops)
for count in (3,5,7,9):
    f=[(-i,i+count) for i in range(1,count+1)]
    for order in (range(1,2*count+1),[q for i,j in f for q in (-i,j)]):
        c=Preferences(2*count,f,order)
        live=set([c._root[1]])
        for i in range(c._root[1],0,-1):
            if i in live: live.update(c._m.nodes[i][1:3])
        print('pairs',count,'nodes',len(live)-1,c.base_nodes,'calls',c.base_calls)
