from multi243 import inputs
from donor_space import Space
import json,sys
donors,t=inputs(sys.argv[1:])
s=Space([d for r,d in donors])
assert s.all.count==32462274099462807291494400
r,d=t[4][1:]
print(json.dumps(dict(refs=[r for r,_ in donors],goal=r,**s.report(d,0,0)),sort_keys=True))
for i in (0,s.all.count//2,s.all.count-1):s.check(s.all.pick(i))
assert max(len(step)for i in range(12)for j in range(i)for step in s.batches(s.donor(i),s.donor(j)))==16
