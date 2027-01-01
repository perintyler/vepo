from pathlib import Path
exec(Path('randoms.py').read_text().split('for m,h,d,reps')[0])
from itertools import permutations
def literal(m,h,r,w):
    obs=[[] for _ in range(h+1)]
    for j in range(r):
        seen=set()
        for g in range(h+1):
            obs[g].append(seen.copy())
            for x in sorted(range(m),key=lambda x:w[x][j]):
                if w[x][j]//m==g:
                    seen.add(x)
                    obs[g].append(seen.copy())
    for k in range(1,h+1):
        col={x:{i for i in range(r) if w[x][i]//m<k} for x in range(m)}
        for x in range(m):
            for y in range(x):
                if col[x]==set(range(r))-col[y]:return False
        for code in set(map(frozenset,col.values())):
            xs=[x for x in col if col[x]==code]
            E=[{(x,y) for x in xs for y in xs if x!=y and all(y not in s or x in s for s in obs[g])} for g in (k-1,k)]
            for l in range(2,len(xs)+1):
                for p in permutations(xs,l):
                    cyc=set(zip(p,p[1:]+p[:1]))
                    if not cyc<=E[0]|E[1]:continue
                    if k==1 and not cyc&E[1]:continue
                    if k==h and not cyc&E[0]:continue
                    if h==1 and not any(i!=j for i in cyc&E[0] for j in cyc&E[1]):continue
                    return False
    return True
for m in range(2,7):
    for h in range(1,6):
        for u in (True,False):
            for i in range(300):
                tick()
                r=rng.randrange(1,10)
                w=sample(m,h,r,u)
                assert (decision(m,h,r,w)[1]=='ok')==literal(m,h,r,w)
print(count)
