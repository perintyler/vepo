from paired682 import *
from repair_rules import scope,toggled

def candidates(a,ids=None):
    if sum(plan.count for plan in a.plans.values())>512:raise OverflowError("ties")
    if ids is None:ids=range(len(a.K))
    ans={}
    for c,plan in a.plans.items():
        for j in range(plan.count):
            u,y,out=a.witness(c,j)
            delta=frozenset(ids[i] for i in a.input^out)
            ans.setdefault((c,delta),(u,y))
    return ans

def guard(a,answers,w):
    rows=set(a.B)
    changed=set()
    for u,y in answers.values():
        for z,hard in [(u,a.B),(y,a.F)]:
            w.charge('hard',len(a.x)+sum(map(len,hard)))
            diff={i for i in a.x if a.x[i]!=z[i]}
            rows.update(toggled(q,diff) for q in hard)
            changed.update(diff)
    frozen=changed.copy()
    for q in a.obs.values():
        w.charge('freeze',len(q))
        if not scope(q).isdisjoint(changed):frozen.update(scope(q))
    rows.update((i if a.x[i] else -i,) for i in frozen)
    w.charge('guards',sum(map(len,rows)),2000000)
    return rows

def upper(a,free,readers,answers,w):
    assert whole(a.x,free,a.B)
    assert readers.keys()==free
    for i,j in readers.items():
        q=truth(a.x,free,a.obs[j])
        assert q and len(q)==1 and abs(next(iter(q)))==i
    for (c,delta),(u,y) in answers.items():
        w.charge('check',sum(map(len,a.B))+sum(map(len,a.F))+sum(map(len,a.obs.values()))*3+sum(map(len,a.D.values()))*2+len(u))
        assert whole(u,free,a.B) and whole(y,free,a.F)
        assert all(truth(u,free,q)==truth(y,free,q) for q in a.D.values())
        for j,q in a.obs.items():
            s=truth(a.x,free,q)
            assert s==truth(u,free,q)
            t=truth(y,free,q)
            assert (s!=t)==(j in delta)
            if s!=t:assert not s and not t
        assert c==(len({a.K[j][0] for j in delta}),sum(a.K[j][2] for j in delta),sum(u[i]!=y[i] for i in a.x))

def merge(w,other):
    for k,n in other.items():w.charge(k,n)

def learn(a,answers,w):
    g=guard(a,answers,w)
    free,rd=cubes(a.x,g,a.K,a.D,w)[1]
    rd=dict(rd)
    upper(a,free,rd,answers,w)
    trace=[]
    for step in range(17):
        ids=[j for j,q in a.obs.items() if not truth(a.x,free,q)]
        D={j:q for j,q in a.D.items() if not truth(a.x,free,q)}
        w.charge('obs',sum(map(len,a.obs.values()))+sum(map(len,a.D.values())))
        small=Pair(a.x,a.B,a.F,D,[a.K[j] for j in ids])
        got=candidates(small,ids)
        merge(w,small.w)
        trace.append([len(free),len(ids),len(got),len(got.keys()-answers.keys())])
        if got.keys()==answers.keys():
            upper(a,free,rd,answers,w)
            return free,rd,trace
        if step==16:raise OverflowError(('refine',trace))
        pin=set()
        for key in got.keys()-answers.keys():
            u,y=got[key]
            w.charge('witness',2*sum(map(len,a.obs.values())))
            before=labels(u,a.obs)
            after=labels(y,a.obs)
            trouble=((before^a.input)|(before^after))-set(ids)
            assert trouble
            choices=[scope(a.obs[j])&free for j in trouble]
            pin.update(min(choices,key=lambda s:(len(s),sorted(s))))
        assert pin and pin<=free
        free-=pin
        for i in pin:del rd[i]
    raise AssertionError

def groups():
    return {p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
def experiment(sample,K):
    p,j,V,B,T,D,x,r=sample
    a=Pair(x,B,B|T,D,K)
    ans=candidates(a)
    assert ans
    work=Work()
    free,rd,trace=learn(a,ans,work)
    direct=Work()
    rng=Random(702)
    S=sorted(free)
    for change in [free,S[:1],S[::2],[i for i in S if rng.randrange(2)]]:
        z=toggle(x,set(change))
        peer=Pair(z,B,B|T,D,K)
        assert peer.input^a.input>=set(rd[i] for i in change)
        assert candidates(peer).keys()==ans.keys()
        merge(direct,peer.w)
    print('case',json.dumps([p,j,len(V),len(free),sorted(c for c,d in ans),trace,dict(a.w),dict(work),dict(direct)]))
    print('proof',json.dumps([p,j,sorted(rd.items()),[[c,sorted(d),sorted(i for i in x if u[i]!=x[i]),sorted(i for i in x if y[i]!=x[i])] for (c,d),(u,y) in sorted(ans.items(),key=lambda t:(t[0][0],sorted(t[0][1])))] ]))

if __name__=='__main__':
    ks=groups()
    for sample in samples():
        try:experiment(sample,ks[sample[0]])
        except OverflowError as exc:print("unknown",sample[:2],str(exc))
