from flat import flat_suite
from collections import Counter
from unittest.mock import patch
d=1<<100
for step in (0,1,d,d+1):
    p=[(j,d,d+(d if step>d and j==0 else step)) for j in range(101)]
    w=Counter()
    with patch('flat.randbelow',return_value=7):
        # Fixed point for reproducible workload only.
        r=flat_suite(p,p,randomize=(step>d),work=w)
    assert len(r.settings)==102
    print(step,len(r.settings),w,r.point,r.failure_bound)
