from effect_spectrum import Budget
from spectrum_circuit import Circuit
from route_priced import Dual
from route_address import intersection,pins
from repair_rules import labels,valid
from route_components import endpoints
from route_saturation import minimum_total_bound,SaturatedRoute
from attached_rules import TRUE
from pathlib import Path
from itertools import product
import gc,json,sys
E=Path(__file__).parent
def setup(z):
    w=Budget()
    chunks=[(p,tuple(q),n) for p,q,n in z['K']]
    obs={i:q for i,(_,q,_) in enumerate(chunks)}
    patterns=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
    hard=set(map(tuple,z['F']))
    a,c,cap=endpoints(set(z['V']),hard,obs,*patterns,w)
    d=sum(a[i]!=c[i] for i in a)
    cap=minimum_total_bound(a,c,hard,cap,w)
    route=SaturatedRoute(a,c,hard,cap,w)
    r=dict(key=z['key'],work=w,peak=cap,distance=d,queries=[])
    lo,hi=d//2,(d+1)//2
    index=Dual(a,c,route.rows,chunks,lo,hi,r)
    return index,route,chunks,r



def avoid(index,events):
    assert len(events)<=6
    z=index.forward
    forbid=[]
    for indices in events:
        no=set()
        for j in indices:
            if j in z.signs:
                no.add(z.signs[j] if j in index.donor else -z.signs[j])
            elif (j in z.on)==(j in index.donor):no.add(0)
        forbid.append(no)
    for mask in range(1<<len(events)):
        q=frozenset().union(*(s for i,s in enumerate(forbid) if mask>>i&1))
        yield None if any(-t in q for t in q) else q

def solve(c,cap,conditions,w):
    pool=Circuit(w)
    roots={None:None}
    def build(no):
        A={0:(0,0)}
        for p in c.live:
            w.charge('scan',1)
            op,x,y,fee=c.proofs[p]
            a=A[x.proof]
            if op=='lit':
                A[p]=a if y not in no else None
                continue
            b=A[y.proof]
            if op=='mul':
                if a is None or b is None:
                    A[p]=None
                    continue
                i,j=a[0],b[0]
                g=pool._gate(True,(i,0),(j,0)) if i and j else i or j
                A[p]=(g,a[1]+b[1])
            else:
                pairs=[(r[0],r[1]+edge.shift-fee) for r,edge in [(a,x),(b,y)] if r is not None]
                if len(pairs)<2:
                    A[p]=pairs[0] if pairs else None
                    continue
                mn=min(v for k,v in pairs)
                g=pool._gate(False,*[(k,v-mn) for k,v in pairs])
                A[p]=(g,mn)
        x=A[c.root.proof]
        return None if x is None else (x[0],x[1]+c.root.shift)
    for no in conditions:
        if no not in roots:roots[no]=build(no)
    w['requests']=len(roots)-1
    live=set()
    stack=[g[0] for g in roots.values() if g]
    while stack:
        i=stack.pop()
        if i and i not in live:
            live.add(i)
            stack.extend(g for g,v in pool.gates[i][1:])
    pool.pool.clear()
    pool.values={0:[1]}
    for i in sorted(live):
        w.charge('live',1)
        pool.values[i]=pool._evaluate(i)
    def one(edge):
        if not edge:return 0,0
        i,shift=edge
        a=pool.values[i]
        w.charge('slice',len(a))
        assert len(a)-1+shift<=8192
        return sum(a),sum(a[:max(0,1+cap-shift)])
    return [one(roots[q]) for q in conditions]

def joint(index,events,r):
    conditions=list(avoid(index,events))
    both=[]
    for c,limit,key in zip(index.circuits,index.bounds,['left','right']):
        gc.collect()
        w=r[key]=Budget()
        w.charge('live',128)
        both.append(solve(c,limit,conditions,w))
    hits=r['intersections']=[intersection(x,y) for x,y in zip(*both)]
    exact=r['exact']=hits.copy()
    for i in range(len(events)):
        for j in range(len(exact)):
            if not (j>>i&1):exact[j]-=exact[j|(1<<i)]
    assert min(exact)>=0 and sum(exact)==hits[0]
    return exact

def real():
    def read(path):return next(z for z in map(json.loads,(E.parent/path).read_text().splitlines()) if z.get('key')==16)
    z=read('buffer881/data.log')
    data=read('unique914/main.log')
    assert data['summary']['actual']==data['summary']['ambiguous']==6
    idx,route,chunks,r=setup(z)
    events=[]
    for t in data['found']:
        need=set(t['needs'])
        js={j for j,(_,q,n) in enumerate(chunks) if set(q)-{TRUE} and set(q)-{TRUE}<=need}
        assert set().union(*(set(chunks[j][1]) for j in js))-{TRUE}==need
        assert js<=set(t['active'])
        events.append(js)
    r['events']=list(map(sorted,events))
    try:
        x=joint(idx,events,r)
        assert sum(x)==read('native894/sweep.log')['volume']
        samples=read('choose898/main.log')
        for tag in ['zero','old','size']:
            for s in samples[tag]['samples']:
                mask=sum(1<<i for i,ids in enumerate(events) if ids<=set(s['active']))
                assert x[mask]
        r['union']=sum(x[1:])
    except OverflowError as exc:r['error']=str(exc)
    print(json.dumps(r,sort_keys=True))
if __name__=='__main__':real()
