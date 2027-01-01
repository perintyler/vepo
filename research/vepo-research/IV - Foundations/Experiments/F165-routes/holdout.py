from routes import Stage,run
from random import Random
from itertools import product
rng=Random(165)
units=saved=cases=0
def tick(n):
    global units
    units+=n
    assert units<=2900000
def score(v):
    total=0
    for i in range(n):
        tick(1)
        j=i
        width=sizes[i]
        while j and v[stages[j].parent]<v[i]:
            j=stages[j].parent
            width=min(width,sizes[j])
        total+=width*stages[i].price
    return total
for n in range(3,8):
    for _ in range(14):
        stages=(Stage(-1,rng.randint(2,8)),)+tuple(Stage(rng.randrange(i),rng.randint(2,8),rng.randint(1,11)) for i in range(1,n))
        sizes=[1]+[stages[s.parent].outputs for s in stages[1:]]
        for R in (1,2,3):
            price=min(score(v) for v in product(range(1,R+1),repeat=n))
            for hard in (True,False):
                tick(n*n*R*4)
                tables=[[min(j,s.outputs-1) if hard else rng.randrange(s.outputs) for j in range(k)] for s,k in zip(stages,sizes)]
                got=run(stages,R,price,lambda batch:{(i,x):tables[i][x] for i,x in batch})
                assert got.schedule.maximum==price and got.spent<=price
                if hard:assert got.spent==price
                saved+=got.spent<price
                path=[]
                for s,f in zip(stages,tables):path.append(f[path[s.parent] if path else 0])
                assert got.states==tuple(path)
                cases+=1
print('trials',cases,'strict savings',saved,'units',units)
