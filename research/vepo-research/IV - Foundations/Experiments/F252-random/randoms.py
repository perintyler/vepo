import random,math
from collections import Counter
rng=random.Random(252)
count=0
def tick():
    global count
    assert count<550000
    count+=1

def sample(m,h,r,uniform):
    # gap index times m plus strict within-gap position
    words=[[] for _ in range(m)]
    for _ in range(r):
        if uniform:
            items=list(range(m+h))
            rng.shuffle(items)
            g=0
            for i,x in enumerate(items):
                if x>=m:g+=1
                else:words[x].append(g*m+(i-g))
        else:
            items=list(range(m))
            rng.shuffle(items)
            for i,x in enumerate(items):words[x].append(rng.randrange(h+1)*m+i)
    return words

def decision(m,h,r,w):
    full=(1<<r)-1
    masks=[[0]*(h+1) for _ in range(m)]
    for i,row in enumerate(w):
        for j,v in enumerate(row):masks[i][v//m]|=1<<j
    rare=min(min((a[0]|a[1]).bit_count(),(a[-1]|a[-2]).bit_count()) for a in masks)
    def edges(g,xs):
        G=set()
        for x in xs:
            for y in xs:
                if x!=y and not any(max(v+1,g*m)<=min(u,(g+1)*m) for u,v in zip(w[x],w[y])):
                    G.add((x,y))
        return G
    codes=[0]*m
    for k in range(1,h+1):
        by={}
        for x in range(m):
            codes[x]|=masks[x][k-1]
            if full^codes[x] in by:return rare,'opposite'
            by.setdefault(codes[x],[]).append(x)
        for c,xs in by.items():
            if len(xs)==1:continue
            if k==1 and c==0:
                if edges(1,xs):return rare,'edge'
            elif k==h and c==full:
                if edges(h-1,xs):return rare,'edge'
            else:
                G=edges(k-1,xs)|edges(k,xs)
                for i in xs:G.update({(a,b) for a,j in G for l,b in G if j==l==i})
                if any(a==b for a,b in G):return rare,'edge' if k in (1,h) else 'interior'
    return rare,'ok'

for m,h,d,reps in [(12,36,0,240),(48,6,1,350),(90,7,1,200)]:
    for uniform in (False,True):
        for c in (-1,0,1):
            r=round((h+1)*(math.log(m)+d*math.log(math.log(m))+c)/2)
            counts=Counter()
            for _ in range(reps):
                tick()
                rare,out=decision(m,h,r,sample(m,h,r,uniform))
                counts[out]+=1
                counts['coverage']+=rare>=1
                counts['strong']+=rare>d
                counts['fp']+=rare>d and out!='ok'
                counts['fn']+=rare<=d and out=='ok'
            print(m,h,r,'order' if uniform else 'gap',reps,[counts[z] for z in
                ['ok','coverage','strong','fp','fn','edge','interior','opposite']])
for m,r in [(16,8),(32,10),(64,12)]:
    good=0
    for i in range(3000):
        tick()
        good+=len({rng.randrange(1<<(r-1)) for x in range(m)})==m
    print('balanced',m,r,good,round(3000*math.prod(1-i/(1<<(r-1)) for i in range(m))))
print('panels',count)
