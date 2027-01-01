import math,random
rng=random.Random(253)
def parameters(m):
    H=round(math.sqrt(m)*math.log(m))
    r=round(H*(math.log(m)+1)/2)
    return H,r

def theory(m,kind):
    H,r=parameters(m)
    den=H*(H+kind)
    return (2*m*math.exp(r*math.log1p(-2/H)),
            2*m*(m-1)*r*(1+kind)/den*math.exp((r-1)*math.log1p(-3/H+(2+kind)/den)))

def panel(m,kind):
    H,r=parameters(m)
    count=[[0]*m for _ in range(2)]
    outer=[[0]*m for _ in range(2)]
    mark=[[None]*m for _ in range(2)]
    for _ in range(r):
        widths=[1.]*4
        remaining=H
        if kind:
            widths=[rng.expovariate() for _ in range(4)]
            remaining=sum(widths)+rng.gammavariate(H-4,1.0)
        sizes=[]
        n=m
        for w in widths:
            k=rng.binomialvariate(n,w/remaining)
            sizes.append(k)
            n-=k
            remaining-=w
        draw=rng.sample(range(m),m-n)
        start=0
        for i,k in enumerate(sizes):
            side,inner=divmod(i,2)
            row=draw[start:start+k]
            start+=k
            for j,x in enumerate(row):
                count[side][x]+=1
                outer[side][x]+=1-inner
                if count[side][x]==1:mark[side][x]=row,j,inner
    zero=pairs=0
    for side in (0,1):
        for x,k in enumerate(count[side]):
            if k==0:zero+=1
            elif k==1:
                row,j,inner=mark[side][x]
                peers=row[:j] if inner else row[j+1:]
                pairs+=sum(outer[side][y]==1-inner for y in peers)
    return zero,pairs

jobs=[(64,450),(256,300),(1024,150)]
assert sum(2*reps for _,reps in jobs)<=4000
expected=sum(2*reps*m*4*parameters(m)[1]/parameters(m)[0] for m,reps in jobs)
assert expected<=60000000
print('mean placements',round(expected))
for kind in (0,1):
    for m,reps in jobs:
        results=[panel(m,kind) for _ in range(reps)]
        means=[sum(w)/reps for w in zip(*results)]
        print(kind,m,*parameters(m),reps,*(round(v,4) for v in theory(m,kind)+tuple(means)),results.count((0,0)))
    z,p=theory(10**16,kind)
    print('large',kind,round(z,4),round(p,4),'limit',round(2/math.e,4),round((1+kind)*math.exp(-1.5),4))
