from combine584 import *
r=Random(584)
w=Work()
for _ in range(400):
    A={j:r.choice([True,False]) for j in range(1,9)}
    O={i:i%2 for i in range(1,7)}
    L=[[{j for j in O if O[j]==k and r.randrange(2)} for _ in range(4)] for k in range(2)]
    rows=[tuple(j*r.choice([1,-1]) for j in r.sample(list(A),r.randint(1,7))) for _ in range(6)]
    Y=project(rows,A,O,L,w)
    for a,b in product([False,True],repeat=2):
        z=A|{7:a,8:b}
        holds=all(satisfies(c,z) for c in Y)
        brute=all(all(satisfies(c,{j:v^(j in x|y) for j,v in z.items()}) for c in rows) for x,y in product(*L))
        assert holds==brute
print('oracle',1600,dict(w))
