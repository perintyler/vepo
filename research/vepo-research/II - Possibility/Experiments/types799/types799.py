from real798 import *
from itertools import product
from math import comb
from nearest_reduce import members

def dif(a,b):
    return tuple(x-y for x,y in zip(a,b))

def outside(root,other,here,w):
    out=0
    for i,j in runs(other,w):
        out|=spread(root,j-i,w)>>j
    return out&here

def toll(a,b,need,w):
    m,n=a.bit_length(),b.bit_length()
    return m*n+sum(prefix(j,m,n)-prefix(i-1,m,n) for i,j in runs(need,w))

def optimum(labels,target,w):
    hist=Counter(labels)
    types=sorted(hist)
    top=tuple(hist[k] for k in types)
    if prod(x+1 for x in top)>80000:raise OverflowError("types")
    if prod((x+1)*(x+2)//2 for x in top)>2000000:raise OverflowError("offers")
    tree=1
    for i in range(1,2*len(labels)-2,2):
        if tree>((1<<8192)-1)//i:raise OverflowError("trees")
        tree*=i
    def states(n):
        return product(*(range(x+1) for x in n))
    support={}
    for s in states(top):
        w.charge('live',1)
        if sum(s)==0:support[s]=1
        else:
            i=next(k for k,n in enumerate(s) if n)
            t=list(s)
            t[i]-=1
            support[s]=convolve(support[tuple(t)],types[i],w)
            assert support[s].bit_length()<=8193
    assert target and target&support[top]==target
    scores={}
    for s in states(top):
        if sum(s)<2:
            scores[s]=0,1
            continue
        allowed=outside(target,support[dif(top,s)],support[s],w)
        assert allowed
        best=None
        for a in states(s):
            w.charge('offers',1)
            b=dif(s,a)
            if a>b or not any(a):continue
            v,c=scores[a]
            u,t=scores[b]
            cost=v+u+toll(support[a],support[b],allowed,w)
            if best is None or cost<best:best,count=cost,0
            if cost==best:
                ways=prod(comb(x,k) for x,k in zip(s,a))
                if a==b:
                    assert ways%2==0
                    ways//=2
                count+=ways*c*t
        assert 0<count<=tree
        scores[s]=best,count
    # Canonical span-first merges for comparison, paying each node separately.
    heap=[(k.bit_length(),(k,),k) for k in labels]
    heapify(heap)
    greedy=0
    while len(heap)>1:
        _,x,a=heappop(heap)
        _,y,b=heappop(heap)
        z=x+y
        partial=Counter(z)
        s=tuple(partial[k] for k in types)
        allowed=outside(target,support[dif(top,s)],support[s],w)
        greedy+=toll(a,b,allowed,w)
        heappush(heap,(support[s].bit_length(),z,support[s]))
    best,count=scores[top]
    assert best<=greedy
    return best,count,tree,greedy,len(scores)

def check(key,args):
    z=Direct(*args,delay=8 if key in ('double','greedy',((16,0),5)) else 2)
    f=Group(z,'small')
    c=f.index.circuit
    w=Budget()
    masks=[1]
    for mul,(a,i),(b,j) in c.gates[1:]:
        w.charge('live',1)
        if mul:r=convolve(masks[a],masks[b],w)
        else:r=(masks[a]<<i)|(masks[b]<<j)
        assert r.bit_length()<=8193
        masks.append(r)
    groups=[]
    for group in f.products:
        w.charge("positions",len(group))
        groups.append(sorted(masks[g] for g,_ in group))
    for tag in ['all','holes']:
        selected=[g for g in groups if tag=='all' or any(k&(k+1) for k in g)]
        if not selected:continue
        seq=max(selected,key=lambda g:(len(g),sum(x.bit_length() for x in g),g))
        sup=1
        for k in seq:sup=convolve(sup,k,w)
        d=min(members(sup),key=lambda j:(abs(j-(sup.bit_length()-1)//2),j))
        print('input',key,tag,len(seq),len(set(seq)),d,seq)
        for mask in (1<<d,sup):
            try:
                r=optimum(seq,mask,w)
                print('opt',key,tag,mask.bit_count(),*r)
            except OverflowError as e:print('unknown',key,tag,str(e))
    print("work",key,dict(w))
if __name__=='__main__':
    for key,args in cases():
        gc.collect()
        check(key,args)
