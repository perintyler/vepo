from oracle import *
def design(sizes,b):
    assert bound(sizes,b)
    labels=partition(sizes)
    large=[x for x in labels if len(x)>1]
    codes={}
    for j,g in enumerate((x for x in labels if len(x)==1)):
        codes[g[0]]=1<<j
    free=set(range(1,(1<<b)-1))-set(codes.values())
    first=sorted(x for x in free if x&1)
    others=sorted(x for x in free if not x&1)
    for g in large:
        codes[g[0]]=first.pop()
        codes[g[1]]=others.pop()
    spare=first+others
    for g in large:
        for i in g[2:]: codes[i]=spare.pop()
    assert not spare and set(codes.values())==set(range(1,(1<<b)-1))
    return labels,codes

def check(sizes,b):
    labels,codes=design(sizes,b)
    seen={}
    for lost in [None]+sorted(codes):
        got=set()
        answer=0
        for j in range(b):
            prefix=(1<<j)-1
            query={x for x,c in codes.items() if c&prefix!=answer or not c>>j&1}
            if lost not in query:
                answer|=1<<j
                got.update(index for index,g in enumerate(labels) if query.intersection(g))
        assert answer not in seen and answer==codes.get(lost,(1<<b)-1)
        assert got=={index for index,g in enumerate(labels) if g!=(lost,)}
        seen[answer]=lost
    return len(seen)
def verify():
    cases=worlds=0
    for b in range(3,7):
        n=(1<<b)-2
        h=n//2
        groups=set()
        if b<=4:
            groups.update(s for s in parts(n) if bound(s,b))
        for s in range(b+1):
            for m in range(1,h+1):
                if 2*m+s<=n:
                    sizes=(1,)*s+(2,)*(m-1)+(n-s-2*(m-1),)
                    if bound(sizes,b): groups.add(sizes)
        for sizes in sorted(groups):
            cases+=1
            worlds+=check(sizes,b)
        print('b',b,'profiles',len(groups))
    print('tested',cases,'all losses',worlds)
    assert worlds<2000000
    print('example',design((1,1,2,2),3))
    pairs=0
    for n in range(4,129,2):
        b=(n-1).bit_length()+5
        h=(1<<(b-1))-1
        for k in range(1,n//2+1):
            p,q=h-k,h-n+k
            assert p>=q>0 and n+p+q==2*h and h-p==k
            assert (1<<(b-5))>=n and h-(n-k)==q
            pairs+=1
    print('padding arithmetic',pairs)
if __name__=='__main__': verify()
