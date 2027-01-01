from history import n,pairs
from splitguard import splitguard
for h in [3,4]:
    rows=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    try:
        z=splitguard(rows,[(i,j,w) for (i,j),w in pairs.items()],5000)
        print(h,z.price,z.visits,z.pruned,z.closures,z.root_bound,flush=True)
    except OverflowError as err:
        print(h,err,flush=True)
