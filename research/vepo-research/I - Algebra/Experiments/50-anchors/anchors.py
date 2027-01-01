from collections import defaultdict

def cover(a,b,N):
    a+=N
    b+=N
    while a<b:
        if a&1:
            yield a
            a+=1
        if b&1:
            b-=1
            yield b
        a//=2
        b//=2

def parents(i,N):
    i+=N
    while i:
        yield i
        i//=2

def optimum(a,b,c):
    n,m=len(a),len(b)
    N=1<<max(n,m).bit_length()
    marks=defaultdict(list)
    last={}
    for j,t in enumerate(b,1):
        marks[t].append((j,last.get(t,0)))
        last[t]=j
    index={}
    path={}
    def put(i,j,score):
        val=(*score,-i,-j)
        for x in parents(i,N):
            for y in parents(j,N):
                c['writes']+=1
                if (x,y) not in index or index[x,y]<val:
                    index[x,y]=val
    def get(i,j,l,r):
        best=None
        for x in cover(l,i,N):
            for y in cover(r,j,N):
                c['reads']+=1
                v=index.get((x,y))
                if v is not None and (best is None or v>best):
                    best=v
        if best is not None:
            k,g,u,v=best
            return (k,g+(i+u!=1 or j+v!=1)),(-u,-v)
    put(0,0,(0,0))
    last={}
    for i,t in enumerate(a,1):
        for j,r in marks.get(t,[]):
            c['pairs']+=1
            trial=get(i,j,last.get(t,0),r)
            if trial:
                (k,g),path[i,j]=trial
                put(i,j,(k+1,g))
        last[t]=i
    value,point=get(n+1,m+1,0,0)
    chain=[]
    while point!=(0,0):
        i,j=point
        chain.append((i-1,j-1))
        point=path[point]
    return value,chain[::-1]

def gaps(a,b,chain):
    x=y=0
    for i,j in chain:
        assert a[i]==b[j] and x<=i and y<=j
        yield (a[x:i],b[y:j]),a[i:i+1]
        x,y=i+1,j+1
    yield (a[x:],b[y:]),a[:0]

def decode(a,b,chain,output):
    i=0
    choices=[]
    for pair,marker in gaps(a,b,chain):
        j=output.index(marker[0],i) if marker else len(output)
        u=output[i:j]
        if u not in pair:
            raise ValueError('invalid gap')
        if pair[0]!=pair[1]:
            choices.append(pair.index(u))
        i=j+len(marker)
    return tuple(choices)
