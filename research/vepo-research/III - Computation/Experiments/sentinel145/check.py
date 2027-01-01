from pathlib import Path
import sys,json
from graphlib import TopologicalSorter,CycleError
from collections import Counter
def read(path):
    ds=json.loads(Path(path).read_text())['trace']
    agg=Counter()
    hist=[]
    for i,d in enumerate(ds):
        z=d['result']['adapt']
        h=z['history']
        hist.append({m:x['history'] for m,x in d['result'].items()})
        if i>=32:
            print(i,{m:(x['positions'],x['calls'],x.get('repeats',0)) for m,x in d['result'].items()})
            continue
        deps=TopologicalSorter()
        nodes=set()
        for a,l in zip(h,d['masks']):
            prev=None
            agg['violations']+=len(a)>l.bit_count()+2
            for e in map(tuple,a):
                if prev:deps.add(e,prev)
                nodes.add(e)
                prev=e
        try:list(deps.static_order())
        except CycleError:agg['cycles']+=1
        agg['lower']+=len(nodes)
    print(agg)
    return hist
assert read(sys.argv[1])==read(sys.argv[2])
print('two fixtures matched all schedules')
