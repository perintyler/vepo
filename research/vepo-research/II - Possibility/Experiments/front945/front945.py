from tight937 import *
from shared944 import available
from cross927 import CrossRoute
from winner930 import HubRoute
from route_packets import compact
E=Path(__file__).parent

def vectors():
    rows=list(map(json.loads,(E.parent/'shared944/main.log').read_text().splitlines()))
    options=defaultdict(set)
    for row in rows[:-1]:
        t=tuple(row['part'])
        options[t].update(frozenset(s) for s in row['sets'])
    out=available(list(options.values()),list(map(len,options)),Budget())
    return [(v+43,u) for v,u,z in out]

def test():
    # 1 and 2 tied. 3 or 4 must have moved when 1 moves, and neither can move before.
    F={(-1,2),(-2,1),(-1,3,4),(-3,1),(-4,1)}
    a=dict.fromkeys(range(1,5),False)
    b=dict.fromkeys(a,True)
    try:CrossRoute(a,b,F,2,Budget())
    except OverflowError as exc:assert str(exc)=='peak lower bound unattained'
    else:raise AssertionError()
    steps,j=CrossRoute(a,b,F,3,Budget()).expand(b,Budget())
    assert max(map(len,steps))==3

def attempt(x,y,F,cap,r):
    for cls in [CrossRoute,HubRoute]:
        if cls==HubRoute and cap>64:continue
        s=dict(work=Budget(),method=cls.__name__,cap=cap)
        r['tries'].append(s)
        w=s['work']
        w.charge('live',128)
        try:
            obj=cls(x,y,F,cap,w)
            steps,j=obj.expand(y,w)
            packed,k,stats=compact(obj,y,steps,j,w)
            assert k==len(packed) and sum(map(len,packed))==sum(x[i]!=y[i] for i in x)
            u=x
            for step in packed:
                assert 0<len(set(step))==len(step)<=cap
                u=toggle(u,step)
                w.charge('valid',len(x)+sum(map(len,F)))
                assert valid(u,F)
            assert u==y
            r.update(steps=packed,peak=max(map(len,packed)))
            return True
        except OverflowError as exc:
            if str(exc)=='peak lower bound unattained':
                s['impossible']=True
                return False
            if 'memory' in str(exc):raise
            s['unknown']=str(exc)
    return None

def frontier(a,b,F,obs,e,r):
    available=[(v,u) for v,u in vectors() if len(u)<=e]
    (v,u),(second,_)=available[:2]
    assert v<second and len(u)==e and all(i>0 for i in u)
    opposed={i for i in a if a[i]!=b[i]}
    assert not opposed&set(u)
    w=r['work']=Budget()
    r.update(v=v,u=u,second=second,tries=[])
    pair=lifts(a,b,F,obs,opposed|set(u),w)
    if isinstance(pair,dict):
        r.update(pair)
        return
    x,y=pair
    assert labels(x,obs)==labels(a,obs) and labels(y,obs)==labels(b,obs)
    assert sum(x[i]!=y[i] for i in x)==586+e
    low=max(v,max(map(len,lifetime(x,y,F,w)[0].values())))
    r.update(start=sorted(i for i in x if x[i]),end=sorted(i for i in y if y[i]),low=low)
    for cap in range(low,low+3):
        ok=attempt(x,y,F,cap,r)
        if ok is None:return
        if ok:
            assert r['peak']==cap
            r['certified']=cap<=second
            return

if __name__=='__main__':
    test()
    q,a,b,F,obs,_=next(z for z in panels() if z[0]['both'])
    print(json.dumps(vectors()))
    for e in [1,2,3]:
        r=dict(e=e)
        try:frontier(a,b,F,obs,e,r)
        except OverflowError as exc:r['error']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
