from test_crosscost import choices
from crosscost import minimize, interactions
from itertools import product,combinations
cases=checked=0
for rows in product(list(product(range(4),repeat=2)),repeat=3):
    windows,m=choices(rows)
    costs={}
    for bits in product(range(2),repeat=3):
        path=[row[z] for row,z in zip(rows,bits)]
        costs[bits]=sum((x&y).bit_count() for x,y in combinations(path,2))
        checked+=1
    expected=min(costs.values())
    opt,n,p,k=minimize(windows,m)
    assert opt==costs[tuple(p[i]-3*(i//2) for i in range(0,6,2))]==expected
    assert n==sum(x==opt for x in costs.values())
    graph=interactions(windows,m)
    order=list(windows)
    for i,j in combinations(range(3),2):
        edge=False
        for b in range(2):
            def score(x,y):
                a=[b]*3
                a[i]=x
                a[j]=y
                return costs[tuple(a)]
            edge|=score(0,0)+score(1,1)!=score(0,1)+score(1,0)
        assert edge==(order[i] in graph[order[j]])
    cases+=1
assert checked<=100000
print(cases,checked)
for n in (2,4,8,16,32,64):
    rows=[]
    for i in range(n):
        pos=sum(1<<j for j in range(n) if (i&j).bit_count()%2==0)
        rows.append((pos,((1<<n)-1)^pos))
    windows,m=choices(rows)
    assert not any(interactions(windows,m).values())
    v,count,path,work=minimize(windows,m)
    print(n,1<<n,work,v,count)
