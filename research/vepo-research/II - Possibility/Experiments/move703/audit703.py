from move703 import *
def detail():
    ks=groups()
    p,j,V,B,T,D,x,r=next(s for s in samples() if s[:2]==((8,0),5))
    a=Pair(x,B,B|T,D,ks[p])
    ans=candidates(a)
    w=Work()
    chosen,c=discover(a,ans,w)
    print("fail",chosen,[a.K[t] for t in chosen.values()],sorted(c for c,d in ans))
    paths={a.K[t][0] for t in chosen.values()}
    reserved=set().union(*(scope(a.obs[t]) for t in chosen.values()))
    for paid in [set(chosen.values()),set()]:
        ids=sorted(a.obs.keys()-paid)
        for waived in [set(),set(chosen),reserved]:
            for unpriced in [set(),paths]:
                lower=Lower(x,B,B|T,D,[a.K[k] for k in ids],waived,unpriced)
                out={(c,frozenset(ids[k] for k in d)) for c,d in lower.effects()}
                print(len(paid),sorted(waived),bool(unpriced),sorted(c for c,d in out),out==ans.keys())
    g=set(chosen)
    direct=ImageFront(toggle(x,g),a.B,a.F,D,a.K)
    print('direct',direct.effects().keys()==predict(a,ans,chosen,g),[c for c,d in direct.effects()])
def run():
    data=[json.loads(l[5:]) for l in Path(__file__).with_name('main.log').read_text().splitlines() if l.startswith('case ')]
    assert len(data)==24
    metrics=[Counter() for j in range(4)]
    print("trials",sum(len(t) for p,j,n,c,t,z,w,d,a in data))
    print("counts",sum(n>0 for p,j,n,*t in data),sum(n for p,j,n,*t in data))
    for p,j,n,c,t,z,w,d,a in data:
        for u,v in zip(metrics,(c,a,w,d)):u.update(v)
    for u in metrics:print(dict(u))
if __name__=='__main__':run();detail()
