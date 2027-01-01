from pathlib import Path
from ast import literal_eval
from orchard import minimum,feasible
from statistics import median
from collections import Counter
points=literal_eval((Path(__file__).parent.parent/'296-grove/panel.txt').read_text().splitlines()[-3])
assert len(points)==89
sizes=[]
widths=[]
rootcounts=[]
for p in points:
    w=minimum(p,[q for q in points if q!=p])
    assert w and [q for q in points if feasible(q,w)]==[p]
    assert len(set(w.paths()))==w.files
    sizes.append(w.files)
    widths.append(w.files_per_root)
    rootcounts.append(w.roots)
    print(*p[:3],w.roots,w.files_per_root,w.files,w.worst,w.empty)
print('files roots',*[ (min(x),median(x),max(x)) for x in (sizes,rootcounts)])
print('widths',sorted(Counter(widths).items()))
