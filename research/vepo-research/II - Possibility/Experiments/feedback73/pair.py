from run import *
import ast
tests=[]
for line in Path('bit.txt').read_text().splitlines():
    if line.startswith('{') and '} (' in line:
        tests.append(first if False else (2,3,3)+ast.literal_eval(line[line.index('('):]))
tests+= [tuple(k+j for k,j in itertools.zip_longest([2,3,3],t,fillvalue=0)) for _,t in json.loads(Path('plan.json').read_text())[1]]
def value(buy,loss):
    level=[1]*21
    for i,k in enumerate(buy):
        caps=[]
        for c,f,r in rows[i]:
            x=f+max(0,min(k,r)-loss.count(i))
            if not caps or caps[-1][1]<x:caps.append((c,x))
        if caps==[(0,1)]:continue
        w['checks']+=sum(21-c for c,x in caps)
        assert w['checks']<=7000000
        level=[max(level[e-c]*x for c,x in caps if c<=e) for e in range(21)]
    return level[-1]
def check(a,b):
    shared=tuple(min(i,j) for i,j in zip(a,b))
    plans=[a,b]
    unique=[[i for i,(x,y) in enumerate(zip(t,shared)) for _ in range(x-y)] for t in plans]
    choices=[]
    for loss in losslist(shared):
        for j,t in enumerate(plans):
            n=min(2-len(loss),len(unique[j]))
            if all(score(t,tuple(sorted(loss+l)))>=V for l in set(itertools.combinations(unique[j],n))):break
        else:return None
        choices.append([loss,j])
    return [shared,choices,plans]
from functools import lru_cache
score=lru_cache(maxsize=100000)(value)
pool=sorted(set(tests))
print(len(pool))
for a,b in itertools.combinations(pool,2):
    ans=check(a,b)
    if ans:
        print('yes',a,b,sum(ans[0]))
        Path('pair.json').write_text(json.dumps(ans))
        break
else:print('none')
print(w,score.cache_info())
