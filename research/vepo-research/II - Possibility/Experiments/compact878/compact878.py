from trace873 import panel,Budget,Path,json
from repair_rules import valid,toggle,holds
from streams866 import layouts,measure
from nearest_reduce import representatives
from collections import defaultdict
from graphlib import TopologicalSorter
E=Path(__file__).parent

def jobs(A,H,steps,w):
    when={i:j for j,g in enumerate(steps) for i in g}
    assert len(when)==sum(map(len,steps))
    edges=set()
    for c in H:
        w.charge('clause',len(c))
        if any(abs(t) not in when and holds(A,t) for t in c):continue
        a,i=min((when[abs(t)],abs(t)) for t in c if abs(t) in when and not holds(A,t))
        b,j=max((when[abs(t)],abs(t)) for t in c if abs(t) in when and holds(A,t))
        assert a<=b
        if i!=j:edges.add((i,j))
    w.charge('edges',len(edges),2000000)
    rep=representatives(set(when),[(-i,j) for i,j in edges],w)
    groups=defaultdict(list)
    for i in when:groups[rep[i]].append(i)
    deps={i:set() for i in groups}
    for i,j in edges:
        if rep[i]!=rep[j]:deps[rep[j]].add(rep[i])
    return groups,deps

def schedule(groups,deps,cap,mode,w):
    order=list(TopologicalSorter(deps).static_order())
    sizes={i:len(g) for i,g in groups.items()}
    downstream=defaultdict(set)
    height={}
    for i in reversed(order):
        height[i]=sizes[i]+max((height[j] for j in downstream[i]),default=0)
        for j in deps[i]:
            w.charge('descendants',1+len(downstream[i]))
            downstream[j].add(i);downstream[j].update(downstream[i])
    score={i:(sizes[i],height[i],len(downstream[i]),-i) for i in order}
    steps=[]
    left=set(order)
    while left:
        batch=[]
        while len(batch)<cap:
            w.charge('scan',sum(len(deps[i])+1 for i in left))
            avail=[i for i in left if len(batch)+sizes[i]<=cap and not (left&deps[i])]
            if not avail:break
            i=max(avail,key=lambda i:(score[i][mode],sizes[i],-i))
            left.remove(i)
            batch.extend(groups[i])
        assert batch
        steps.append(sorted(batch))
    return steps

def adjacent(steps,cap):
    out=[]
    for g in steps:
        if not out or len(out[-1])+len(g)>cap:out.append([])
        out[-1].extend(g)
    return out

def verify(A,C,H,steps,cap,w):
    assert sum(map(len,steps))==sum(A[i]!=C[i] for i in A)
    cost=len(A)+sum(len(c)+1 for c in H)
    for g in steps:
        w.charge('verify',cost)
        assert 0<len(g)<=cap
        A=toggle(A,g)
        assert valid(A,H)
    assert A==C

def leg(A,C,H,steps,cap,w):
    groups,deps=jobs(A,H,steps,w)
    paths=[steps,adjacent(steps,cap)]+[schedule(groups,deps,cap,i,w) for i in range(3)]
    lower=(sum(map(len,steps))+cap-1)//cap if cap else 0
    for path in paths:
        verify(A,C,H,path,cap,w)
        assert len(path)>=lower
    return min(paths,key=len),dict(lower=lower,counts=list(map(len,paths)),jobs=len(groups))

def images(x,steps,K,w):
    yield x,layouts(x,K,w)[0]
    for g in steps:
        x=toggle(x,g)
        yield x,layouts(x,K,w)[0]

def data():
    selected={r['key']:r for r in map(json.loads,(E.parent/'branch877/main.log').read_text().splitlines())}
    for row,route,K,w in panel():
        A,C=route.start,route.end
        z=selected[row['key']]
        mid={i:i in z['selected'] for i in A}
        yield row,route,K,mid,z
if __name__=='__main__':
    for row,route,K,mid,z in data():
        w=Budget()
        A,C,H,cap=route.start,route.end,route.hard,route.cap
        split=z['split']
        old=z['steps']
        a,l=leg(A,mid,H,old[:split],cap,w)
        b,r=leg(mid,C,H,old[split:],cap,w)
        packed=a+b
        info=dict(key=row['key'],left=l,right=r,peak=cap,steps=packed,split=len(a),work=w)
        if 'error' in row:
            for name,steps in [('old',old),('new',packed)]:
                info[name]=measure(images(A,steps,K,w),K,w)
        print(json.dumps(info,sort_keys=True))
