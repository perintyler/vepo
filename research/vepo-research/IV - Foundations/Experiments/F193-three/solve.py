from functools import cache
from itertools import product,permutations
from collections import Counter
E=(-1,)*4
def tick():
    global steps
    assert steps<1250000
    steps+=1
steps=0
def put(x,i,v):return x[:i]+(v,)+x[i+1:]
def forced(x):
    return x[:2]==(1,1) or x[2:]==(1,1) or 0 in x[:2] and 0 in x[2:]
@cache
def one(x,h):
    tick()
    if forced(x):return 0
    return 1+min(max(one(put(x,i,v),h) for v in (0,1) if h[i] in (-1,v)) for i in range(4) if x[i]==-1)
@cache
def ok(x,H,r):
    tick()
    if not H:return True
    if any(sum(one(row,head) for row,head in zip(x,h))>r for h in H):return False
    live=[i for i,a in enumerate(x) if not forced(a)]
    if len(H)==1 or not live:return True
    if len(live)<len(x):
        return ok(tuple(x[i] for i in live),tuple(sorted(set(tuple(h[i] for i in live) for h in H))),r)
    choices=[]
    for j,row in enumerate(x):
        for i,a in enumerate(row):
            if a!=-1:continue
            sub=[(put(x,j,put(row,i,v)),tuple(h for h in H if h[j][i] in (-1,v)),r-1) for v in range(2)]
            choices.append(sorted(sub,key=lambda z:-len(z[1])))
    for paths in sorted(choices,key=lambda z:sum(len(p[1]) for p in z)):
        if all(ok(*path) for path in paths):return True
    return False
code=[p for p in permutations(range(4)) if p[1]==p[0]^1]
def canon(v):
    return v==min(tuple(p[i] for i in v) for p in code)
def solve():
    stats=Counter()
    for z in (0,1,2):
        for idx in product(range(4),repeat=4):
            if not canon(idx):continue
            for sign in product(range(2),repeat=3):
                values=(0,)+sign
                if all(values[j]==values[k] or idx[j]!=idx[k] for j in range(4) for k in range(j)):
                    stats['full prefix']+=1
                    continue
                for m in (0,1):
                    H=tuple((put(E,0,j//2),put(E,0 if j<2 else z,j%2),put(E,idx[j],m^values[j])) for j in range(4))
                    if not ok((E,)*3,H,9):
                        stats['reject '+str(m)]+=1
                        break
                else:
                    print('success',z,idx,values,steps,flush=True)
                    stats['pass']+=1
        print('progress',z,stats,steps,flush=True)
if __name__=='__main__':solve()
