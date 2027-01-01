from events916 import *
from collections import Counter
from route_priced import *
from attached_rules import TRUE
E=Path(__file__).parent
class Early(DualMasks):
    def degree(self,j,R):
        return (self.ids[j] in self.early,*super().degree(j,R))

class Pivot:
    """Certify the band interpolation before collapsing any hidden choices."""

    accept = SuffixIndex.accept

    def __init__(self, start, end, rows, chunks, low, high, out, events, tier):
        require(pins(start) & pins(end) <= rows)
        self.distance = sum((start[i] != end[i] for i in start))
        require(0 <= low <= high <= self.distance)
        self.bounds = (high, self.distance - low)
        self.donor = labels(start, {j: q for j, (_, q, _) in enumerate(chunks)})
        self.order, self.rep = interval_order(start, rows, chunks, out.setdefault("certificate", Budget()))
        w = out.setdefault("dual", Budget())
        raw, pay, flags = formula(start, pins(start), rows, {}, chunks, w)
        require(pay == set(start))
        simple, V, fixed, rep = closure(raw, pay | set(flags), w)
        z = self.forward = Projection()
        z.signs = {j: rep[i] for i, j in flags.items() if i in rep}
        z.visible = set(map(abs, z.signs.values()))
        z.on = {j for i, j in flags.items() if i in fixed}
        costs = defaultdict(lambda: [0, 0])
        constant = [0, 0]
        for i in pay:
            for j, s in enumerate((1, 1 if start[i] == end[i] else -1)):
                if i in rep:
                    costs[s * rep[i]][j] += 1
                else:
                    require(i in fixed or -i in fixed)
                    constant[j] += int(s * i in fixed)
        circuit = TwinCircuit(w)
        compiler = Early(circuit, z.visible, costs)
        freq=Counter()
        for event in events:freq.update(set(abs(z.signs[j]) for j in event if j in z.signs))
        bound=tier or max(freq.values(),default=1)
        compiler.early={t for t,n in freq.items() if n>=bound}
        out.update(freq=sorted(freq.values()),early=len(compiler.early))
        root = compiler.solve(V, frozenset((tuple(sorted(c)) for c in simple)))
        require(root is not None)
        self.circuits = circuit.finalize(root.moved(constant))
        w["liveproof"] = len(self.circuits[0].live)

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
    return route,chunks,r



def real():
    def read(path):return next(z for z in map(json.loads,(E.parent/path).read_text().splitlines()) if z.get('key')==16)
    z=read('buffer881/data.log')
    data=read('unique914/main.log')
    assert data['summary']['actual']==data['summary']['ambiguous']==6
    route,chunks,r=setup(z)
    events=[]
    for t in data['found']:
        need=set(t['needs'])
        js={j for j,(_,q,n) in enumerate(chunks) if set(q)-{TRUE} and set(q)-{TRUE}<=need}
        assert set().union(*(set(chunks[j][1]) for j in js))-{TRUE}==need
        assert js<=set(t['active'])
        events.append(js)
    r['events']=list(map(sorted,events))
    try:
        r['tier']=tier=int(sys.argv[1])
        d=r['distance']
        idx=Pivot(route.start,route.end,route.rows,chunks,d//2,(d+1)//2,r,events,tier)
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
