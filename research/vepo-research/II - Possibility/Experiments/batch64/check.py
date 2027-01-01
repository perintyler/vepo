from real import *
from itertools import product,combinations,combinations_with_replacement
import random,ast
def worst(rows,buy,F,w):
    res=[]
    for attack in combinations_with_replacement(range(len(rows)),F):
        loss=Counter(attack)
        if any(loss[i]>buy[i] for i in loss): continue
        dp=[1]+[0]*20
        for i,(free,paid) in enumerate(rows):
            avail=free+paid[loss[i]:buy[i]]
            vals=[sum(a<=c for a in avail) for c in range(4)]
            dp=[max(dp[e-c]*vals[c] for c in range(min(e,3)+1)) for e in range(21)]
        res.append(max(dp))
        w['scenarios']+=1
        if res[-1]<10**12: return res[-1]
    assert 0<len(res)<=1000
    return min(res)
def greedy(rows):
    buy=[len(paid) for free,paid in rows]
    w=Counter()
    for i in range(len(rows)):
        while buy[i]>0:
            buy[i]-=1
            if worst(rows,buy,2,w)<10**12:
                buy[i]+=1
                break
    return sum(buy),w
for i,filename in enumerate(['zero','1','2']):
    entries=ast.literal_eval(Path(filename+'.txt').read_text().splitlines()[1])
    rows=[files[p] for p in orders()[i]]
    for f,((q,buy),number) in enumerate(entries):
        w=Counter()
        floor=worst(rows,buy,f,w)
        assert q==sum(buy) and floor>=10**12
        print('check',i,f,q,number,w,floor,flush=True)
    print('greedy',i,greedy(rows),flush=True)
