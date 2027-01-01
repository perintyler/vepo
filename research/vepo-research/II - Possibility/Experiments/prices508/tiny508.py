from prices508 import *
from itertools import combinations
for rows in [[[1,1,0],[0,1,1],[1,0,1]],[[6,5,0],[6,5,0],[0,5,10]],[[5,0,0],[0,3,0],[0,0,1]],[[3,2,1],[1,2,3]]]:
    seq=order(rows)
    p=certify(rows,seq)
    exact=all(sum(top)+d==max(sum(max(r[i] for i in s) for r in rows) for s in combinations(range(3),k+1)) for k,(_,d,top) in enumerate(seq))
    print('integer exact',exact)
    if p is not None:
        assert exact
        verify(rows,seq,p,True)
    if rows[0]==[1,1,0]:assert exact and p is None
