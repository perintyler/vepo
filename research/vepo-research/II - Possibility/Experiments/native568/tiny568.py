from engine568 import *
from itertools import product
print(subprocess.check_output([EXE,'--version'],text=True).strip())
V={1,2,3}
C=[(1,2),(-1,-2)]
N=10**392+1
F=[('p',0,1,TRUE,3,N),('p',1,2,TRUE,2,N),('p',2,1,3,1,0),('p',3,2,3,1,N),('p',4,-3,TRUE,1,N//2)]
target=[False]*len(F)
for limit in (1,2,3,4):
    scores=[]
    for vals in product([False,True],repeat=3):
        x=dict(enumerate(vals,1))
        if all(satisfies(c,x) for c in C):
            y=labels(F,x)
            if sum(b for i,(*_,b,v) in enumerate(F) if y[i])<=limit:
                scores.append(sum(b*(N-v if y[i] else v) for i,(*_,b,v) in enumerate(F)))
    head,ans=run('tiny'+str(limit),V,C,F,N,target,limit)
    if not scores:assert head=='unsat'
    else:assert head=='sat' and ans[0]==min(scores)
