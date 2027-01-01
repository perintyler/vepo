from learn702 import *
from lower703 import Lower
from image_front import ImageFront
from lift_front import add

def discover(a,ans,w):
    changed=set().union(*(d for c,d in ans))
    busy={a.K[j][0] for j in changed}
    diff={i for u,y in ans.values() for i in a.x if u[i]!=y[i]}
    drift={i for u,y in ans.values() for i in a.x if u[i]!=a.x[i]}
    forced,_=simplify_units(sorted(a.F|signed(a.D,labels(a.x,a.D))),w)
    flags={j for j,q in a.obs.items() if (j in a.input and set(q)<=(forced|{TRUE})) or (j not in a.input and any(-t in forced for t in q))}
    forbid=set(map(tuple,a.D.values()))
    fixed=changed|{j for j,q in a.obs.items() if tuple(q) in forbid}
    occurrences=defaultdict(list)
    for j,q in a.obs.items():
        for i in scope(q):occurrences[i].append(j)
    anchors=[a.x]+[u for u,y in ans.values()]
    blocked=defaultdict(list)
    for z in anchors:
        for r in a.B:
            w.charge('row',len(r))
            if TRUE in r or any(-t in r for t in r):continue
            edge={abs(t) for t in r if holds(z,t)}
            assert edge
            for i in edge:blocked[i].append(edge)
    count=Counter()
    good={}
    for i in sorted(a.x.keys()-diff-drift):
        if any(len(h)==1 for h in blocked[i]):continue
        w.charge('terms',sum(len(a.obs[j]) for j in occurrences[i])*len(anchors))
        def changes(z):
            return {j for j in occurrences[i] if truth(z,{i},a.obs[j])}
        delta=changes(a.x)
        if len(delta)!=1 or delta&fixed or any(changes(u)!=delta for u in anchors):continue
        count['singleton']+=1
        j=next(iter(delta))
        if j not in flags:continue
        count['forced']+=1
        if a.K[j][0] in busy or scope(a.obs[j])&diff:continue
        count['eligible']+=1
        good[i]=j
    used=set()
    selected={}
    for i,j in sorted(good.items(),key=lambda p:(len(scope(a.obs[p[1]])),len(blocked[p[0]]),p[0])):
        if any(h<=selected.keys()|{i} for h in blocked[i]):continue
        if any(scope(a.obs[k])&selected.keys() for k in occurrences[i]):continue
        if scope(a.obs[j])&used:continue
        selected[i]=j
        used.update(scope(a.obs[j]))
    return selected,dict(count)

def check(a,ans,selected,w):
    free=set(selected)
    paid=set(selected.values())
    assert len(paid)==len(selected)
    assert whole(a.x,free,a.B)
    assert all(not truth(a.x,free,q) for q in a.D.values())
    assert {j for j,q in a.obs.items() if truth(a.x,free,q)}==paid
    used=set()
    paths=set()
    forced,_=simplify_units(sorted(a.F|signed(a.D,labels(a.x,a.D))),w)
    for i,j in selected.items():
        q=a.obs[j]
        assert truth(a.x,free,q) in [{i},{-i}]
        assert (set(q)<=(forced|{TRUE}) if j in a.input else any(-t in forced for t in q))
        assert not scope(q)&used
        used.update(scope(q))
        paths.add(a.K[j][0])
    for (c,d),(u,y) in ans.items():
        w.charge('upper',sum(map(len,a.B))+sum(map(len,a.F))+sum(map(len,a.obs.values()))*3+len(a.x))
        assert whole(u,free,a.B) and valid(y,a.F)
        assert all(truth(a.x,free,q)==truth(u,free,q) for q in a.obs.values())
        assert all(u[i]==a.x[i] for i in free)
        assert labels(y,a.obs)^a.input==d
        assert not {a.K[j][0] for j in d}&paths
        assert not {i for i in u if u[i]!=y[i]}&used
    ids=sorted(a.obs.keys()-paid)
    lower=Lower(a.x,a.B,a.F,a.D,[a.K[j] for j in ids],used,paths)
    out={(c,frozenset(ids[i] for i in d)) for c,d in lower.effects()}
    merge(w,lower.work)
    return out==ans.keys()

def predict(a,ans,selected,g):
    paid={selected[i] for i in g}
    offset=len({a.K[j][0] for j in paid}),sum(a.K[j][2] for j in paid),len(g)
    return {(add(c,offset),d|paid) for c,d in ans}

def probe(a,ans,selected,w):
    rng=Random(703)
    ids=sorted(selected)
    for g in [ids,ids[:1],ids[::2],[i for i in ids if rng.randrange(2)]]:
        z=toggle(a.x,set(g))
        direct=ImageFront(z,a.B,a.F,a.D,a.K)
        assert direct.effects().keys()==predict(a,ans,selected,g)
        merge(w,direct.work)

def run(sample,K):
    p,j,V,B,T,D,x,r=sample
    a=Pair(x,B,B|T,D,K)
    ans=candidates(a)
    w=Work()
    direct=Work()
    chosen,counts=discover(a,ans,w)
    trial=[]
    while chosen:
        ok=check(a,ans,chosen,w)
        trial.append([len(chosen),ok])
        if ok:break
        chosen=dict(list(chosen.items())[:len(chosen)//2])
    if chosen:probe(a,ans,chosen,direct)
    print('case',json.dumps([p,j,len(chosen),counts,trial,sorted(chosen.items()),dict(w),dict(direct),dict(a.w)]))
if __name__=='__main__':
    ks=groups()
    for s in samples():
        try:run(s,ks[s[0]])
        except OverflowError as exc:print("unknown",s[:2],str(exc))
