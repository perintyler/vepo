from policy import Solver
from math import inf
p=Solver()
search={}
for n in range(1,20):
    for k in range(1,min(n,5)+1):
        for d in range(1,min(n,6)+1):
            for b in range(n*2):
                seq=[]
                for u in range(n+1):
                    x=p.plan(u,n-u,d,k,b)[0]
                    if x==inf:break
                    seq.append(x)
                if any(y>x+1 for x,y in zip(seq,seq[1:])):
                    search.setdefault('jump',(n,d,k,b,seq))
                if max((seq[i]-i for i in range(len(seq))),default=0)>0:raise AssertionError()
                for j in range(1,len(seq)-1):
                    if seq[j]-j>seq[j-1]-(j-1) and seq[j]-j>seq[j+1]-(j+1):
                        search.setdefault('interior',(n,d,k,b,seq))
    print(n,p.steps,search,flush=True)
    if p.steps>310000:break
