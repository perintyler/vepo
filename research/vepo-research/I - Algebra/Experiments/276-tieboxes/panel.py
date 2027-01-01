from pathlib import Path
import json
from ast import literal_eval
from tieboxes import boxes,holes,le
from portfolio import parse
from crosscost import score
from collections import Counter
from progress import _bits
d=Path(__file__).parent.parent
ps,m,w,t=parse(json.loads((d/'264-portfolio/workflow.json').read_text()))
pts=[literal_eval(line) for line in (d/'275-triples/panel.txt').read_text().splitlines()[1:]]
ceiling=sum(w.values())
upper=score(Counter(f for a in m.values() for f in _bits(a)))
assert len(pts)==13 and all(not le(a,b) for i,a in enumerate(pts) for j,b in enumerate(pts) if i!=j)
gaps=holes(pts,(ceiling,ceiling,upper))
print(len(gaps),ceiling,upper,flush=True)
nodes,roots,stats=boxes(ps,m,w,pts+gaps)
print(stats,len(nodes))
assert all(roots[:len(pts)]) and not any(roots[len(pts):])
print([nodes[r][0] for r in roots[:len(pts)]],sum(nodes[r][0] for r in roots))
