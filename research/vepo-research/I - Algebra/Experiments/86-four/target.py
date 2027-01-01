from search import generate,test,C,rng
from slopes import options
from pathlib import Path
cases=[]
for line in Path(__file__).with_name('all.txt').read_text().splitlines()[:-1]:
    x,y=line.split()[:2]
    cases.append((list(map(int,x)),list(map(int,y))))
S=list(options(4))
def fill(x,y,d):
    v=[[ -b,b,-a,a] for a,b in d]
    return generate(x,y,v)
trials=0
for i,(x,y) in enumerate(cases):
    for d in S:
        if i>1:d=[d[1],d[0],d[2],d[3]]
        p,q=fill(x,y,d)
        trials+=1
        if test(p,q):
            print(x,y,d,p,q,trials);exit()
print(trials,C)
