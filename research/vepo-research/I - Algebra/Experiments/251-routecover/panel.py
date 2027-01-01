from source import *
from stairs import lower,certify
from ast import literal_eval
from pathlib import Path
from ancestral import first_path, arcs
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
m={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
from routecover import covers, minimum
from collections import Counter
print(TIP, len(base),len(m),len(idx),sum(k.bit_count() for k in m.values()))
pairs,stats=covers(base,m)
print("covers",len(pairs),len(set(pairs.values())),stats,Counter(x.bit_count() for x in pairs.values()),flush=True)
best,counts=minimum(pairs.values())
print("basis",best.bit_count(),counts,sum((k&best).bit_count() for k in m.values()),hex(best),flush=True)
assert all(best&x for x in pairs.values())
assert set(covers(base,{e:v&best for e,v in m.items()})[0])==set(pairs)
