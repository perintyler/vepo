from split876 import *
from itertools import combinations
V=set(range(1,9))
for rows,expected in [([(1,i) for i in V-{1}],1), (list(combinations(V,2)),7)]:
    r=cut(V,rows,V,Budget())
    assert r['degree']==7 and r['branches'][0][-1]==expected
    print(r)
x=cut(V,[(1,i) for i in V-{1}],V-{1},Budget())
assert x['degree']==1 and x['max_hidden']==7
print(x)
