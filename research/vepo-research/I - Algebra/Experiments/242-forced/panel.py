from input import *
from inevitable import find,verify
from pathlib import Path
summary=(Path(__file__).parent.parent/'241-maxport'/'panel.txt').read_text().splitlines()
prices={int(s):int(k) for _,s,k,*rest in (line.split() for line in summary if line.startswith('case '))}
for line in summary:
    if line.startswith('project ') and 'jumps=((' in line:
        prices[int(line.split()[1])]=int(line.split()[2])
assert len(prices)==248 and sum(prices.values())==367
checks=moves=0
counts=Counter()
print(TIP)
for s in range(1,len(d)):
    a=(1<<s)-1
    z=find(d,a,164)
    assert len(z.pairs)<=prices[s]
    if z.pairs:assert verify(d,a,164,z.pairs)
    counts[prices[s],len(z.pairs)]+=1
    checks+=z.checks
    moves+=z.moves
    assert max(checks,moves)<=1000000
    print(s,prices[s],len(z.pairs),z.pairs)
print(checks,moves,counts)
