from learn702 import *
from fresh662 import trials
from product_proof import universal,term
from image_front import signed

def donors():
    doc=defaultdict(list)
    for line in (Path(__file__).parent.parent/'exactlift666/sample.log').read_text().splitlines():
        if line.startswith('sample '):
            p,j,h,r,_=json.loads(line[7:])
            if j in [10,11]:doc[tuple(p)].append((j,int(h,16)))
    ks=groups()
    for p,V,B,T,D in trials():
        for j,h in doc[p]:
            y={i:bool(h>>i&1) for i in V}
            assert valid(y,B|T)
            yield p,j,y,B,B|T,D,ks[p]
def candidates(y,B,F,D,K,w):
    obs={j:q for j,(p,q,n) in enumerate(K)}
    need=defaultdict(list)
    hard=defaultdict(list)
    inc=defaultdict(list)
    for r in F:
        w.charge('hard',len(r))
        good=[t for t in set(r) if holds(y,t)]
        assert good
        for i in scope(r):hard[i].append(r)
        if len(good)==1:need[abs(good[0])].append(r)
    for j,q in obs.items():
        for i in scope(q):inc[i].append(j)
    count=Counter()
    calls=signed(D,labels(y,D))
    success=[]
    for i in sorted(y):
        if not need[i] or not inc[i]:continue
        options=set.intersection(*(set(scope(r)) for r in need[i]))-{i}
        if not options:continue
        w.charge('old',len(y)+sum(map(len,B))+sum(map(len,D.values())))
        x=toggle(y,{i})
        if not valid(x,B) or labels(x,D)!=labels(y,D):continue
        count['left']+=1
        for j in sorted(options):
            w.charge('other',len(y)+sum(map(len,F))+sum(map(len,D.values())))
            z=toggle(y,{i,j})
            if not valid(z,F) or labels(z,D)!=labels(y,D):continue
            count['both']+=1
            local={k:obs[k] for k in set(inc[i]+inc[j])}
            old=labels(x,local)
            left=labels(y,local)^old
            right=labels(z,local)^old
            if not left-right or not right-left:continue
            count['visible']+=1
            pins={k:q for k,q in local.items() if k not in left&right}
            if simplify_units(sorted(F|calls|signed(pins,old)),w) is not None:continue
            count['contradiction']+=1
            success.append((i,j,sorted(pins)))
    return success,count
def combine(y,B,F,D,K,selected,w):
    x=toggle(y,{i for i,j,ls in selected})
    switches={v:i for i,j,ls in selected for v in [i,j]}
    if len(switches)!=2*len(selected):return False
    w.charge('sum',sum(map(len,F))+sum(map(len,B))+sum(map(len,D.values()))+len(K)*2)
    if not valid(x,B):return False
    if any(term(y,switches,(-t for t in r)) is not None for r in F):return False
    for q in D.values():
        a=term(y,switches,q)
        if a or (a is None)==all(holds(x,t) for t in q):return False
    for i,j,ls in selected:
        for k in ls:
            q=K[k][1]
            if scope(q)&(switches.keys()-{i,j}):return False
            base=all(holds(x,t) for t in q)
            z=term(y,switches,q)
            if (z is None or z==frozenset()) and (z is not None)!=base:return False
    return True
def solve(y,B,F,D,K):
    w=Work()
    c,count=candidates(y,B,F,D,K,w)
    best=[]
    for order in [c,list(reversed(c)),sorted(c,key=lambda a:len(a[2]))]:
        s=[]
        for t in order:
            if combine(y,B,F,D,K,s+[t],w):s.append(t)
        if len(s)>len(best):best=s
    return best,count,w
if __name__=='__main__':
    for p,j,*args in donors():
        try:s,c,w=solve(*args)
        except OverflowError as e:print("unknown",p,j,str(e));continue
        print("case",json.dumps([p,j,len(s),dict(c),dict(w),s]))
