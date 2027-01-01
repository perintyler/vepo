from paired import *
from itertools import combinations
for n in (4,8,12,16):
    for label,ms,L in [('complete',[i|j for i,j in combinations(bits((1<<n)-1),2)],n*n//4),('star',[(1<<i)|1 for i in range(1,n)],n//2)]:
        f=Data(([[] for _ in ms],ms,n))
        run(label+str(n),f,L,True)
