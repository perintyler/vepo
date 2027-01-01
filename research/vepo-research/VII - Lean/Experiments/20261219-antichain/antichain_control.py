"""Direct distances and maximal reduction, including disconnected chains."""
from itertools import combinations,product
from depth_control import old,rows,winner

def query(d,extra,word):
    def answer(k):
        dist = rows({**old(k),**extra})
        w = [x for x in dict.fromkeys(word) if all(x==y or x not in dist[y] for y in word)]
        p = winner(dist,w) if len(w)>1 else None
        return w,p[1] if p else None
    u,a = answer(d)
    v,b = answer(d+1)
    assert u==v
    m=len(u)
    if a!=b:
        assert m>=2 and m*d < (m-1)*(len(extra)-m)
    return u,a,b

def fan(d,m,short):
    j = d*m//(m-1)+1-short
    extra = {200+i:[199+i if i else 0] for i in range(j)}
    word = list(range(200+j,200+j+m))
    for x in word[:-1]:
        extra[x]=[199+j,1]
    extra[word[-1]]=[0]
    assert query(d,extra,word+[word[0],0])==(word,0 if short else 2,0)

def disconnected(d,m,offset):
    j=d+1+offset
    extra = {200+i:[199+i] if i else [] for i in range(j)}
    word = list(range(200+j,200+j+m))
    for i,x in enumerate(word):
        extra[x]=[199+j-offset*(i%2),i%2]
    target=199+j-offset
    assert query(d,extra,word)==(word,target,target)

def small():
    labels=(0,1,10,11,12)
    n=0
    for masks in product(range(4),range(8),range(16)):
        extra = {x:[y for j,y in enumerate(labels[:i+2]) if z&(1<<j)]
                 for i,(x,z) in enumerate(zip(labels[2:],masks))}
        for k in range(2,6):
            for w in combinations(labels,k):
                _,a,b = query(1,extra,w)
                assert a==b
                n+=1
    return n

if __name__=="__main__":
    print("all forward three-node extensions, operand subsets",small())
    n=0
    for d in range(1,26):
        for m in range(2,18):
            for bit in (0,1):
                fan(d,m,bit)
                disconnected(d,m,bit)
                n+=1
    print(n,"fan and",n,"disconnected comparisons passed")
