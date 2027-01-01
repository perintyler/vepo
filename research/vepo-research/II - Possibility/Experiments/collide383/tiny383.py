from count383 import *
from random import Random
import io,contextlib
r=Random(383)
total=0
for j in range(40):
    V=set(range(1,8+j%3))
    Q=[1,2,3,4];a,b=5,6
    C=[(-6,5)]
    for _ in range(j%9):C.append(tuple(sorted(x*r.choice([-1,1]) for x in r.sample(sorted(V),4))))
    with contextlib.redirect_stdout(io.StringIO()):M=project(V,C,set(Q)|{5,6},{():1,(-1,):6},Work())
    A,B=masses(M,Q,a,b)
    words=[w for w in product([0,1],repeat=len(V))if valid({i for i,x in enumerate(w,1)if x},C)]
    if not words:continue
    h=sum(x[:4]==y[:4]for x in words for y in words)
    total+=len(words)**2
    assert sum(M.values())==len(words)and prob(A+B,A+B)==h/len(words)**2
    if j==0:assert prob(A+B,A+B)==1/16
print('pairs',total)
