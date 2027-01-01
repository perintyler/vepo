from bridge923 import *
from route_packets import compact
E=Path(__file__).parent

def distance(x,y):return sum(x[i]!=y[i] for i in x)
def check(a,b,F,cap,models):
    out=dict(cap=cap,distinct=len(models),cases=[])
    def make(ids):return {j:j in ids for j in a}
    def legs(x):return distance(x,a)+distance(x,b)
    for ids in sorted(models,key=lambda q:(legs(make(q)),q))[:10]:
        w=Budget()
        y=make(ids)
        assert valid(y,F)
        s=dict(extra=legs(y)-distance(a,b),work=w)
        out['cases'].append(s)
        try:
            w.charge('live',128)
            halves=[(a,y),(y,b)]
            peaks=s['floors']=[max(map(len,lifetime(x,t,F,w)[0].values()),default=0) for x,t in halves]
            if max(peaks)>cap:continue
            steps=[]
            for x,t in halves:
                route=SaturatedRoute(x,t,F,cap,w)
                raw,j=route.expand(t,w)
                assert j==len(raw)
                packed,split,info=compact(route,t,raw,j,w)
                assert split==len(packed) and sum(map(len,packed))==distance(x,t)
                steps.extend(packed)
            x=a
            for g in steps:
                w.charge('validate',len(a)+sum(map(len,F)))
                x=toggle(x,g)
                assert valid(x,F) and 0<len(g)<=cap
            assert x==b
            out.update(steps=steps,total=legs(y),mid=ids,peak=max(map(len,steps)))
            break
        except OverflowError as exc:
            s['error']=str(exc)
            if 'memory' in str(exc):break
    return out

def controls():
    a=[0]
    for t in [1,2,3,1,4,5,6,4]:a.append(a[-1]^(1<<t))
    for i,x in enumerate(a):
        assert all((x^y).bit_count()>1 for y in a[i+2:])
        assert (a[0]^x).bit_count()+(x^a[-1]).bit_count()<len(a)-1
    test()
    ok={0,2,12,14,3,11,9,13}
    ms=[{j:bool(i>>(j-1)&1) for j in range(1,5)} for i in range(16)]
    F={tuple(-j if m[j] else j for j in m) for i,m in enumerate(ms) if i not in ok}
    sol=check(ms[0],ms[14],F,1,{tuple(j for j in ms[i] if ms[i][j]) for i in ok-{0,14}})
    return sol

if __name__=='__main__':
    old={r['key']:r for r in map(json.loads,(E.parent/'bridge923/main.log').read_text().splitlines())}
    print(json.dumps(controls(),sort_keys=True),flush=True)
    for k,a,b,F,obs,r in cases():
        if k not in [80,8,16]:continue
        trial=check(a,b,F,r['lower'],{tuple(m) for i,t,m in old[k]['splits']})
        print(json.dumps(dict(trial,key=k),sort_keys=True),flush=True)

