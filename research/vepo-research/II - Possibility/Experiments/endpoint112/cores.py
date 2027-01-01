from endpoint import *
from functools import reduce
from operator import and_
def components(n,sets):
    parts=list(bits((1<<n)-1))
    for m in sets:
        p=union(v for v in parts if m&v)
        parts=[v for v in parts if not v&m]+[p]
    return sorted([p.bit_count() for p in parts],reverse=True)
for tag in tags:
    f=Family(tag)
    big=[{a for a in bag if a.bit_count()>=10} for bag in (f.old,f.new)]
    small=[a for bag in (f.old,f.new) for a in bag if 1<a.bit_count()<10]
    left,right=[reduce(and_,bag) for bag in big]
    block=left&right
    print(tag,len(big[0]),len(big[1]),'common',left.bit_count(),right.bit_count(),block.bit_count(),'residual',components(f.n,small)[:6])
    for i,P in enumerate([left,right]):
        print('fix',i,components(f.n,[a&~P for a in small+list(big[i]) if a&~P])[:6])
    print(f.d.visits)
