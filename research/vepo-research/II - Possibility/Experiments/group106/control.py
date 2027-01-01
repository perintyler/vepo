from group import *
from trace_index import eliminate
from itertools import combinations
forms={4:1,8:2,16:3}
for r in (1,2,3):
    for subset in combinations(forms,r):
        try:eliminate(forms,sum(subset),3)
        except ValueError:assert r==3
        else:assert r<3
for desired in range(0,32,4):
    actual=any(desired==sum(b for b,m in forms.items() if (m&x).bit_count()&1) for x in range(4))
    assert actual==(desired.bit_count()%2==0)
print('exact parity obstruction verified')
