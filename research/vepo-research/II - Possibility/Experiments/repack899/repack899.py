from effect_spectrum import Budget
from route_packets import jobs,schedule
from repair_rules import toggle,valid,labels
from pathlib import Path
import json
E=Path(__file__).parent
def row(f):
    return next(z for z in map(json.loads,(E.parent/(f+'.log')).read_text().splitlines()) if z['key']==8)

def reverse(groups,deps,cap,w):
    flipped={j:set() for j in groups}
    for i,parents in deps.items():
        for j in parents:flipped[j].add(i)
    return schedule(groups,flipped,cap,w)[::-1]

def advance(groups,deps,cap,steps,w):
    layers=list(map(set,steps))
    when={i:j for j,layer in enumerate(layers) for i in layer}
    location={v:when[part[0]] for v,part in groups.items()}
    for v,part in groups.items():
        assert all(when[t]==location[v] for t in part)
    for v in sorted(groups,key=lambda i:(-location[i],i)):
        part=groups[v]
        first=max((location[p] for p in deps[v]),default=0)
        for k in range(first,location[v]):
            w.charge('probe',1)
            if len(layers[k])+len(part)<=cap:
                layers[location[v]].difference_update(part)
                layers[k].update(part)
                location[v]=k
                break
    return [sorted(z) for z in layers if z]

def verify(A,C,F,steps,cap,w):
    seen=set()
    for step in steps:
        w.charge('verify',sum(1+len(c) for c in F)+len(A))
        assert valid(A,F) and 0<len(step)==len(set(step))<=cap and seen.isdisjoint(step)
        A=toggle(A,step);seen.update(step)
    assert A==C and valid(C,F)

def test(w):
    groups={i:[2*i,2*i+1] for i in range(3)}
    assert len(reverse(groups,{i:set() for i in groups},3,w))==3>2
    assert reverse({1:[1],2:[2]},{1:set(),2:{1}},2,w)==[[1,2]]
    a=dict.fromkeys(range(1,4),False)
    b=dict.fromkeys(a,True)
    F={(1,-2,-3)}
    _,dep=jobs(a,F,[[1],[2],[3]],w)
    assert 1 in dep[3]
    verify(a,b,F,[[3],[1],[2]],1,w)

def go():
    w=Budget()
    w.charge('live',1)
    test(w)
    z=row('buffer881/data')
    r=row('choose898/main')
    cap=r['peak']
    q=r['zero']['samples'][-1]
    assert q['rank']==r['volume']-1
    M={i:i in q['selected'] for i in z['V']}
    F=set(map(tuple,z['F']))
    obs={j:tuple(g) for j,(_,g,_) in enumerate(z['K'])}
    assert sorted(labels(M,obs))==q['active']
    legs=[q['steps'][:q['split']],q['steps'][q['split']:]]
    def endpoint(steps,bits):
        endpoint=toggle(M,{t for step in steps for t in step})
        assert labels(endpoint,obs)==labels({i:i in bits for i in M},obs)
        return endpoint
    A,C=[endpoint(x,b) for x,b in zip(legs,z['inputs'])]
    assert sum(A[i]!=C[i] for i in A)==r['distance']==298
    assert {v for row in legs[0] for v in row}.isdisjoint(v for row in legs[1] for v in row)
    result=[]
    for a,b,steps in [(A,M,legs[0]),(M,C,legs[1])]:
        groups,deps=jobs(a,F,steps,w)
        assert len(groups)<=5000
        variants=dict(original=steps,forward=schedule(groups,deps,cap,w),reverse=reverse(groups,deps,cap,w),advance=advance(groups,deps,cap,steps,w))
        for x in variants.values():verify(a,b,F,x,cap,w)
        result.append(dict(groups=len(groups),arcs=sum(map(len,deps.values())),lengths={k:len(v) for k,v in variants.items()},best=min(variants.values(),key=len)))
    w.charge('live',128)
    print(json.dumps(dict(work=w,result=result),sort_keys=True))
if __name__=='__main__':go()
