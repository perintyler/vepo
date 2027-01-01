from reduce import v,vals,check
from adaptive_spectrum_control import ready,optima
from functools import cache
reduced=[0]*64
for i,c in [(5, 1), (13, -1), (14, 1), (25, -1), (26, -1), (27, 1), (28, -1), (29, 1), (45, 1), (46, -1), (52, -1), (58, 1), (59, -1), (60, 1), (61, -1)]:
    reduced[i]=c
def evalTree(t):
    @cache
    def best(m,a,d):
        if ready([y for i,y in enumerate(t) if i&m==a]):return (1,None)
        if d==0:return (100,None)
        scores=[]
        for i in range(6):
            if m>>i&1:continue
            l,x=best(m|1<<i,a,d-1)
            r,y=best(m|1<<i,a|1<<i,d-1)
            scores.append((l+r,(i,x,y)))
        return min(scores)
    return [best(0,0,d) for d in (2,3,4,6)]
if __name__=='__main__':
    for p in [v,reduced]:
        t=vals(p)
        for m in range(64):
            for a in range(64):
                if a&m==a:
                    assert check(p,m,a)==ready([y for i,y in enumerate(t) if i&m==a])
        print(optima(t),evalTree(t)[1:])

