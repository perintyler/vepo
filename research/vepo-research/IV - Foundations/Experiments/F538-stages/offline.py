from pathlib import Path
import json, sys, itertools
from reuse_waves import plan, inspect

refs = ["4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d",
        "d8206f57212fea1cdbdf2c89e49644ceb815d502a3ac37c5547538556dc519df",
        "cbeb61b36d2810a2dd761a4edd0c50cd425a342b3068b0cc5db951299cef6671",
        "e8621a9f541c29985d0952be6771b0356eb395ee08373a4e24bcb7ddd7e7b9f3"]
names = "forecast_plan panel_price stopped_price agreement_design moment_panel signed_probe pair_design grid_filters reuse_waves".split()
sites = tuple(itertools.product("AB", range(9)))
cases = tuple(itertools.product(range(3), repeat=2))
down = tuple((2 << i)-1 for i in range(9))
s = plan(down,2)
assert s.reads == 12 and s.sequential == 10
live = sys.argv[1:]==["--next"]
data = json.load(sys.stdin) if live else json.loads(Path(__file__).with_name("capture.json").read_text())
visited = set()
history = []
def read(kind, a, b, batch):
    keys = [(kind,refs[r], "research/foundations/"+("test_" if side=="A" else "")+names[i]+".py")
            for side,i in batch for r in ((a,a+1) if side=="A" else (b,b+1))]
    missing = [key for key in keys if " ".join(key) not in data]
    if missing:
        assert live
        print(json.dumps(missing))
        sys.exit()
    states = []
    for key in keys:
        label = " ".join(key)
        visited.add(label)
        exists, mode, equal_to_head = data[label]
        assert type(exists) is bool
        assert (exists and mode is False and equal_to_head is True) or (
            not exists and mode is None and equal_to_head is None)
        states.append(exists)
    return tuple(i!=j for i,j in zip(states[::2], states[1::2]))

for a,b in cases:
    trace = {}
    def probe(batch):
        assert trace.keys().isdisjoint(batch)
        ans = read("scheduled",a,b,batch)
        trace.update(zip(batch,ans))
        return ans
    out = inspect(down,s,probe,budget=12)
    history.append((a,b,out,trace))
for a,b,out,trace in history:
    table = dict(zip(sites,read("oracle",a,b,sites)))
    assert all(table[k]==v for k,v in trace.items())
    assert all(v==(i//3==(a if side=="A" else b)) for (side,i),v in table.items())
    hazards = {(i,j) for i in range(9) for j in range(i+1) if table["A",i] and table["B",j]}
    assert bool(hazards)==(a>=b)
    if hazards:
        assert out.witness in hazards and all(trace[k] for k in zip("AB",out.witness))
    else:
        assert out.witness is None
        assert all(trace.get(("A",i)) is False or trace.get(("B",j)) is False
                   for i in range(9) for j in range(i+1))
    # Promise-aware decision tree, challenged independently by Sol.
    trusted = not table["B",6] if table["A",3] else table["A",6] or table["B",0]
    assert trusted == bool(hazards)
    assert out.reads == (6 if (a,b)==(2,0) else 12)
assert set(data)==visited and len(visited)<=144
if live:
    print("[]")
else:
    for a,b,out,trace in history:
        print(a,b,out.batches,out.reads,out.witness,"promise",2 if a==1 else 3)
    print("total",sum(o.reads for a,b,o,t in history),"of",18*9)
    for k in ("scheduled","oracle"):
        print(k,sum(x.startswith(k) for x in visited),sum(v[0] for x,v in data.items() if x.startswith(k)))
