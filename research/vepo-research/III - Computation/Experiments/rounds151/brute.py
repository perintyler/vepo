from optimize import solve,stages
from itertools import product,combinations
from functools import cache
import sys
print(sys.version)
work=states=0
def run(dims):
    global work,states
    layers=[];n=0
    for k in dims:
        layers.append(tuple(range(n,n+k)));n+=k
    rows=list(product(*layers))
    cases=tuple(sorted(set(tuple(next((x for x in row if m>>x&1),n+(m>>n)) for row in rows) for m in range(1<<(n+1)))))
    @cache
    def decide(ids,r):
        global work,states
        assert states<395000
        states+=1
        if len(ids)<=1:return 0
        if not r:return 99
        varying=[q for q in range(len(rows)) if len({cases[i][q] for i in ids})>1]
        best=len(varying)
        for w in range(1,len(varying)):
            if w>=best:break
            for batch in combinations(varying,w):
                assert work+len(ids)<2900000
                work+=len(ids)
                groups={}
                for i in ids:groups.setdefault(tuple(cases[i][j] for j in batch),[]).append(i)
                worst=0
                for z in groups.values():
                    worst=max(worst,decide(tuple(z),r-1))
                    if w+worst>=best:break
                best=min(best,w+worst)
        return best
    for r in range(1,min(len(stages(layers)),4)+1):
        a=decide(tuple(range(len(cases))),r)
        print(dims,r,a,solve(stages(layers),r)[0],work,states,flush=True)
        assert a==solve(stages(layers),r)[0]
for dims in [(2,2),(3,),(2,3),(3,2),(2,2,2)]:run(dims)

