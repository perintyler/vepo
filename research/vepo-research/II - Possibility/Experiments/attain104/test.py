from branch import *
from random import Random
rng=Random(10402)
w=Counter()
for rep in range(128):
    inputs=range(1<<rng.randrange(1,6))
    n=rng.randrange(1,10)
    table=[]
    for j in range(n):
        rows=[rng.choice(inputs) for _ in range(rng.randrange(1,6))]
        table.append((len(inputs)-1,[(x,sum(((x&a).bit_count()%2)<<i for i,a in enumerate(rows))) for x in inputs]))
    opt=max(len({row[x][1] for m,row in table}) for x in inputs)
    assert solve(table,opt,w)[0]<=opt
    val,(assigned,x)=solve(table,opt-1,w)
    assert val==opt and len({row[x][1] for m,row in table})==opt
print('tiny',w)
