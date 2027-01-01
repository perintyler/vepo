from test_cumulative import *
import json
from pathlib import Path
rng=Random(13801)
seen=Counter()
for n in range(2,8):
    paths=list(range(n))
    for _ in range(18):
        a=[rng.randrange(1,1<<n) for _ in range(7)]
        b=[(m&-m)|rng.randrange(1<<n) for m in a]
        p=Scheduler(paths,a,b,Budget()).solve()
        if p['upper']!=p['lower']:
            seen['open']+=1
            continue
        try:res=solve(paths,a,b,p)
        except ValueError:
            seen['gap']+=1
            continue
        assert (p['upper'],res['total'])==brute(paths,a,b)
        seen[n]+=1
print(seen)
e=Path(__file__).resolve().parent
results,checked=[json.loads((e/(k+'.json')).read_bytes()) for k in ('cached','checked')]
for tag,r in results.items():
    assert r['total']==checked[tag]['total'] and r['plan']['upper']==checked[tag]['peak']
    assert r['total']==int(next(row.split()[1] for row in (e/'first.log').read_text().splitlines() if row.startswith(tag)))
    print(tag,r['total'],r['plan']['upper'],r['work']['states'],checked[tag]['work']['states'])
for obj in (results,checked):
    for k in ('work','peak_work','construction'):
        print(k,sum((Counter(r[k]) for r in obj.values()),Counter()))
