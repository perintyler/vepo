from pair708 import *
from symbol707 import Solver,Map
from core706 import all_effects
from tiny706 import truthset
def proof(y,B,F,D,K,chosen):
    w=Work()
    x=toggle(y,{i for i,j,ls in chosen})
    assert valid(x,B)
    sw={v:i for i,j,ls in chosen for v in [i,j]}
    assert len(sw)==2*len(chosen)
    universal(y,sw,F,w)
    fixed=labels(x,D)
    for j,q in D.items():
        assert term(y,sw,q)==(frozenset() if j in fixed else None)
    for i,j,ls in chosen:
        obs={k:K[k][1] for k in ls}
        old=labels(x,obs)
        for k,q in obs.items():
            activity=term(y,sw,q)
            if activity:
                assert activity in ({i},{-i})
            else:assert (k in old)==(activity is not None)
        assert simplify_units(sorted(F|signed(D,fixed)|signed(obs,old)),w) is None
    return x,w
def known():
    data=[json.loads(l[5:]) for l in Path(__file__).with_name('pair.log').read_text().splitlines() if l.startswith('case ')]
    assert len(data)==18
    for (p,j,y,B,F,D,K),(q,t,n,c,w,s) in zip(donors(),data,strict=True):
        assert tuple(q)==p and t==j and n==len(s)
        x,u=proof(y,B,F,D,K,s)
        yield p,j,y,B,F,D,K,s,x,u
def audit():
    for p,j,y,B,F,D,K,s,x,u in known():
        if not s:continue
        try:
            ix=Solver(x,B,F,D,K)
            z=Map(range(len(K)))
            a=z.compile(ix.root)
            count=z.sizes[a[0]]
            assert count>=1<<len(s)
            if count<=512:
                expected=all_effects(ix.root,Work())
                assert count==len(expected)
                assert all(z.select(a,t) in expected for t in range(count))
            for rank in {0,count-1,count//2}:
                m,f=z.select(a,rank)
                assert z.rank(a,m)==(rank,f)
            print("exact",p,j,len(s),count,z.live(a),a[1],dict(z.w),ix.work['states'],ix.work['scan'],dict(u))
        except OverflowError as e:print("unknown",p,j,str(e))
def tiny():
    x=dict.fromkeys(range(1,5),False)
    K=[(i,(i,TRUE),1) for i in x]
    F={(1,2),(3,4)}
    grid=[dict(zip(x,s)) for s in product([True,False],repeat=4)]
    y=x|{1:True,3:True}
    s=[[1,2,[0,1]],[3,4,[2,3]]]
    assert proof(y,set(),F,{},K,s)[0]==x and len(truthset(x,set(),F,{},K,grid))==4
    for extra in [{(-2,-4)},set()]:
        bad=F|extra if extra else {(1,2)}
        try:proof(y,set(),bad,{},K,s)
        except (AssertionError,ValueError):print('rejected',bad,len(truthset(x,set(),bad,{},K,grid)))
        else:raise AssertionError
if __name__=='__main__':tiny();audit()
