from history import *
from splitguard import splitguard
for h in [3,4]:
    rows=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    z=splitguard(rows,[(i,j,w) for (i,j),w in pairs.items()],5000)
    x=z.phases
    assert all(x[i]<=x[j] for i,j in pairs)
    d=sum(row[k] for row,k in zip(rows,x))
    splits=sum(w for (i,j),w in pairs.items() if x[i]!=x[j])
    assert d+splits==z.price
    idx=Index()
    total=Plan()
    work=Counter()
    roots=0
    for p in range(h):
        batch=[e for i,job in enumerate(jobs) if x[i]==p for e in job]
        plan=fold(batch,work)
        roots+=len(plan.roots)
        assert idx.execute(plan)
        total=compose(total,plan)
    assert total==ref and idx.files==final and roots==len(paths)+splits
    print(h,z.price,z.visits,z.pruned,z.closures,z.root_bound,d,splits,roots,
          dict(idx.work),dict(work),flush=True)
    print(''.join(map(str,x)),flush=True)
