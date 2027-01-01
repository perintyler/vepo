from run import *
from itertools import combinations,combinations_with_replacement
import ast
def read(num):
    line=next(s for s in Path('bit.txt').read_text().splitlines() if s.startswith(str(num)+' ('))
    return (2,3,3)+ast.literal_eval(line[len(str(num)):])
plans=[(2,3,3)+tuple(json.loads(Path('plan.json').read_text())[1][0][1][3:]),read({0,3}),read({1,2,4})]
def arm(loss):
    if len(loss)==0:return 0
    if all(i==0 for i in loss):return 1
    return 2
def verify():
    assert all(len(t)==len(rows) and sum(t)==81 and all(0<=k<=r[-1][2] for k,r in zip(t,rows)) for t in plans)
    assert all(r[1][0]==1 and r[1][2]==k for k,r in zip([2,3,3],rows))
    Path('three.json').write_text(json.dumps([names,plans]))
    counts=Counter()
    vals={}
    for n in range(3):
        for fails in combinations(range(81),n):
            early=tuple((0,0,1,1,1,2,2,2)[i] for i in fails if i<8)
            j=arm(early)
            plan=plans[j]
            counts[j]+=1
            keys=[(i,k) for i,c in enumerate(plan) for k in range(1,c+1)]
            removed=[keys[i] for i in fails]
            # Distinct attack signature per price band, including actual key ranks.
            z=(j,tuple((i,next(c for c,f,r in rows[i] if k<=r)) for i,k in removed))
            if z in vals: continue
            dp=[1]*21
            for i,k in enumerate(plan):
                menu=[]
                for c,f,r in rows[i]:
                    v=f+min(k,r)-sum(p==i and rank<=r for p,rank in removed)
                    if not menu or menu[-1][1]<v: menu.append((c,v))
                if menu==[(0,1)]:continue
                new=[0]*21
                for c,v in menu:
                    w['ops']+=21-c
                    for e in range(c,21):new[e]=max(new[e],v*dp[e-c])
                dp=new
            assert dp[20]>=V
            vals[z]=dp[20]
    print(counts,len(vals),min((v,k) for k,v in vals.items()),w)
    print('union',sum(map(max,zip(*plans))))
verify()
# Adversary forbids first one-edit key on paths 0 and 1.
dp=[[1]*81 for e in range(21)]
for i,row in enumerate(rows):
    nxt=[[0]*81 for e in range(21)]
    for k in range(81):
        last=0
        for c,f,r in row:
            if max(0,r-int(i in (0,1)))<k or f+k<=last: continue
            last=f+k
            w['lower']+=(21-c)*(81-k)
            for e in range(c,21):
                for q in range(k,81):nxt[e][q]=max(nxt[e][q],dp[e-c][q-k]*last)
    dp=nxt
print('78..80',dp[20][78:],w)
assert dp[20][78]<V<=dp[20][79]
assert sum(w.values())<9000000
