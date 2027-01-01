from itertools import permutations
from certify import certify
from test_certify import clean,panel
ops=0
for n in range(1,6):
    sets=[tuple(i for i in range(n) if mask>>i&1) for mask in range(1<<n)]
    policies=[{'row_caps':a,'column_caps':b} for a in sets for b in sets]+[{'total_cap':True}]
    worst=[0]*len(policies)
    caps=[0]*len(policies)
    tested=failures=invalid=0
    if n<=3:
        boards=({divmod(k,n) for k in range(n*n) if z>>k&1} for z in range(1<<(n*n)))
    else:
        boards=(set(enumerate(p)) for p in permutations(range(n)))
    for S in boards:
        rows=[sum(i==r for r,c in S) for i in range(n)]
        cols=[sum(i==c for r,c in S) for i in range(n)]
        valid=rows==cols==[1]*n
        p=panel(n,S)
        for t,entry in enumerate(policies):
            assert ops<450000
            ops+=1
            honest=(len(S)<=n if 'total_cap' in entry else
                    all(rows[i]<=1 for i in entry['row_caps']) and all(cols[j]<=1 for j in entry['column_caps']))
            r=certify(p,inspect=clean,**entry)
            cells=[z for batch in r.batches for z in batch]
            assert r.sources==len(set(cells))==len(cells)<=r.limit
            if r.columns is not None:
                assert sorted(r.columns)==list(range(n))
                assert set(enumerate(r.columns))<=S&set(cells)
            if honest:
                tested+=1
                assert (r.columns is not None)==valid
                if valid:assert set(enumerate(r.columns))==S
                worst[t]=max(worst[t],r.sources)
                caps[t]=r.limit
            else:
                invalid+=1
                failures+=int(r.columns is not None)
    assert worst==caps
    print(n,len(policies),tested,invalid,failures,ops,flush=True)
