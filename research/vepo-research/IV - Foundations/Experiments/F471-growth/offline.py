from itertools import combinations
from collections import Counter
units=0
def charge(n=1):
    global units
    assert units+n<=750000
    units+=n

def tail(n):
    return (0,4,5 if n==5 else 8)[n%3]
def groups(n):
    start=n-tail(n)
    for g in range(0,start,3):
        yield tuple(tuple(3*g+3*e+i for e in range(3) if e!=i)+(3*g+4*i,) for i in range(3))
    base=3*start
    if tail(n)==4:
        yield tuple(tuple(base+x for x in row) for row in ((3,6,9),(1,7,10),(2,5,8),(0,4,11)))
    if tail(n) in (5,8):
        sched=('012 304 314 423 012' if tail(n)==5 else '012 102 013 342 345 467 576 657')
        count=Counter()
        block=[]
        for row in sched.split():
            files=[]
            for e in map(int,row):
                files.append(base+3*e+count[e])
                count[e]+=1
            block.append(tuple(files))
        yield tuple(block[:4])
        yield tuple(block[4:])

def records(n):
    rows=[]
    pairs=set()
    for block in groups(n):
        for i,j in combinations(range(len(block)),2):
            a,b=block[i][j-1],block[j][i]
            assert a//3!=b//3
            pairs.add(tuple(sorted((a,b))))
        rows.extend(block)
    assert len(rows)==n and sorted(sum(rows,()))==list(range(3*n))
    assert len(set(sum(tuple(pairs),())))==2*len(pairs)
    assert all(len({v//3 for v in row})==3 for row in rows)
    return rows,pairs

for n in range(3,61):
    charge(10*n)
    rows,pairs=records(n)
    newer,links=records(n+1)
    first=min(n-tail(n),n+1-tail(n+1))
    assert first>=n-8 and rows[:first]==newer[:first]
    assert {p for p in pairs if p[0]<3*first}=={p for p in links if p[0]<3*first}
    lost=sum(len(set(a)-set(b)) for a,b in zip(rows,newer))
    edits=sum(set(a)!=set(b) for a,b in zip(rows,newer))
    if n%3==0:assert lost==edits==2 and pairs<=links
    if n<=11:print('append',n,'suffix',n-first,'old edits and moves',edits,lost,'pair deletes adds',len(pairs-links),len(links-pairs))
    if n>32:continue
    cost=0
    for i in range(n+1):
        active=set()
        for j in range(i,n+1):
            charge(n)
            active.update(range(3*j,3*j+3) if j<n else (3*n-3,3*n-2))
            for block in groups(n):
                m=sum(0<len(set(row)&active)<3 for row in block)
                cost+=2*m-int(m>=3)
    target=(5*n*(2*n+1)//3+4,(10*n*n+16*n-8)//3,(10*n*n+21*n-22)//3+4)[n%3]
    assert cost==target,(n,cost,target)
print('charged incl replay',2*units)
