from itertools import product
from crossed import Crossed,replay,vote
from progress import _bits
from fanout import Deadlines
g=Crossed(1,1)
policies=list(product((False,True),repeat=2))
prefixes=probes=leaves=0
def check(seq,done):
    global prefixes,probes,leaves
    prefixes+=1
    words=[''.join(g.names[i][0] for i in seq if g.teams[i]==a) for a in range(3)]
    a,b,h=words
    legal=not (g.down[-1]&~(done|1<<9))
    for policy in policies:
        latest=(vote(a,*policy,"A"),vote(b,*policy,"B"),'w' in h,'w' in h and 'h' in h)
        def permits(u,v,w,j): return w and (j or u or v)
        assert permits(*latest)==legal
        possible=[{vote(s[:k],*policy,source) for k in range(len(s)+1)} for s,source in ((a,'A'),(b,'B'))]
        possible.extend([{False,latest[2]},{False,latest[3]}])
        for msgs in product(*possible):
            probes+=1
            assert probes<=1000000
            assert not permits(*msgs) or legal
    if len(seq)==9:leaves+=1
    for v in _bits(511&~done):
        if not g.down[v]&~(done|1<<v):check(seq+[v],done|1<<v)
check([],0)
print(prefixes,leaves,probes)
runs=events=0
for m in range(1,6):
    g=Crossed(m,m)
    for k in range(2):
        z=Deadlines(g.down,g.teams,g.order(k))
        assert z.counts().forced==8*m
    for policies_m in product(policies,repeat=m):
        fees=[replay(g,g.order(k),policies_m) for k in range(2)]
        assert sum(fees)==16*m+m*sum(2-a-b for a,b in policies_m)
        runs+=2
        events+=2*len(g.teams)
print(runs,events)
for m in (1,10,100):
    g=Crossed(m,m)
    print(m,len(g.down),[replay(g,g.order(0),[p]*m) for p in policies],[replay(g,g.order(1),[p]*m) for p in policies])
