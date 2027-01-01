import json,sys
from pathlib import Path
from graphlib import TopologicalSorter,CycleError
def analyze(hist):
    nodes=set()
    order=TopologicalSorter()
    for h in hist:
        last=None
        for q in map(tuple,h):
            nodes.add(q)
            if last:order.add(q,last)
            last=q
    try:
        tuple(order.static_order())
        return len(nodes),0
    except CycleError as e:return len(nodes),1
def read(path):
    ts=json.loads(Path(path).read_text())['trace']
    hist=[e['result']['rank']['history'] for e in ts]
    print('bounds',tuple(map(sum,zip(*(analyze(h) for h in hist[:32])))),analyze(sum(hist[:32],[])))
    for i in range(32,36):
        print(i,analyze(hist[i]),{m:(z['positions'],z['calls']) for m,z in ts[i]['result'].items()})
    return hist
assert read(sys.argv[1])==read(sys.argv[2])
print('independent fixture decisions match')
