from budget395 import *
from collections import defaultdict,deque
from pathlib import Path
def dataset(rep):
    for name,file in [('basis',PAIRS),('opt',WITNESSES)]:
        for j,pair in enumerate(json.loads(file.read_bytes())):
            a,b=[{rep[i]for i in decode(x,rep)}for x in pair]
            yield name+str(j),a,b
    row=next(s.split()for s in (Path(__file__).parent.parent/'blocked396'/'main.log').read_text().splitlines()if s.startswith('endpoints'))
    a,b=[{rep[i]for i in decode(x,rep)}for x in row[1:]]
    yield 'blocked',a,b
def index(R):
    I=defaultdict(list)
    for c in R:
        assert len(c)>1
        for x in c:I[-x].append(c)
    return I
def contradict(I,hybrid,fixed,w):
    reasons={x:frozenset([abs(x)])for x in fixed}
    reasons.update({x:frozenset()for x in hybrid})
    assert all(-x not in reasons for x in reasons)
    queue=deque(sorted(hybrid)+sorted(fixed))
    w.charge('seed',len(queue))
    while queue:
        x=queue.popleft()
        for c in I[x]:
            w.charge("visits",len(c))
            if any(t in reasons for t in c):continue
            unknown=[t for t in c if -t not in reasons]
            if len(unknown)>1:continue
            core=frozenset().union(*(reasons[-t]for t in c if -t in reasons))
            if not unknown:return core
            t=unknown[0];reasons[t]=core;queue.append(t)
    return None
def learn(I,h,a,b,domain,w):
    f={i if i in a else -i for i in domain}
    core=set();rows=[]
    for signs in product([-1,1],repeat=len(h)):
        row={i*s for i,s in zip(sorted(h),signs)}
        if row&h in [a&h,b&h]:continue
        witness=contradict(I,row,f,w)
        if witness is None:return
        core.update(witness);rows.append(row)
    assert core and core<=domain and rows
    checks={x for x in f if abs(x)in core}
    assert all(contradict(I,row,checks,w)is not None for row in rows)
    return frozenset(core)
def infer(V,R,H,W,a,b,mode,w):
    assert valid(a,R)and valid(b,R)
    G=[] if mode=='learn' else required(R,H,a,b,w)
    bound,taken=pack(G,W)
    if mode=='base':return bound,G
    I=index(R)
    available=set(V)-(a^b)-taken
    for h in H:
        if h<=a^b:
            while g:=learn(I,h,a,b,available,w):
                G.append(g);available-=g;bound+=min(W[v] for v in g)
    return bound,G
def run():
    V,C,rep,R,L=data();W=Counter(rep.values())
    for mode in ['base','learn','combined']:
        w=Work()
        for tag,a,b in dataset(rep):
            try:k,G=infer(L,R,targets(),W,a,b,mode,w)
            except OverflowError:print('cap',mode,tag,w);break
            print(mode,tag,k,list(map(len,G)),sorted(G[-1])if tag=='blocked'and G else '',flush=True)
        print(mode,w)
if __name__=='__main__':run()
