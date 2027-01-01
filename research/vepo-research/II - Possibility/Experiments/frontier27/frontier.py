from dataclasses import dataclass
from heapq import heapify,heappop,heappush

def bits(x):
    while x:
        k=x&-x
        yield k.bit_length()-1
        x-=k

@dataclass
class Stats:
    states:int=0
    labels:int=0
    products:int=0
    steps:int=0
    hits:int=0
    options:int=0

def merge(out,k,gain,count,packed):
    if k>=len(out):
        out.extend([None]*(k+1-len(out)))
    val=out[k]
    if val is None or gain>val[0]: out[k]=gain,count,packed
    elif gain==val[0]: out[k]=gain,count+val[1],min(packed,val[2])

def solve(gains,up,anchor=None,off=0,*,stats=None):
    n=len(gains)
    full=(1<<n)-1
    st=stats or Stats()
    down=[0]*n
    for i,row in enumerate(up):
        for j in bits(row): down[j]|=1<<i
    near=[u|d for u,d in zip(up,down)]
    forbidden=0
    for i in bits(off): forbidden|=down[i]
    if anchor!=None:
        assert not forbidden&anchor and all(not up[i]&~anchor for i in bits(anchor))
    memo={0:[(0,1,0)]}
    def step(inc=1):
        if st.steps+inc>4000000: raise OverflowError('adjacency')
        st.steps+=inc

    def product(parts):
        heap=[(len(p),i,p) for i,p in enumerate(parts)]
        heapify(heap)
        serial=len(parts)
        while len(heap)>1:
            x,_,a=heappop(heap)
            y,_,b=heappop(heap)
            if st.products+x*y>3000000: raise OverflowError('convolution')
            st.products+=x*y
            out=[None]*(x+y-1)
            for k,(av,ac,am) in enumerate(a):
                for j,(bv,bc,bm) in enumerate(b):
                    merge(out,k+j,av+bv,ac*bc,am|bm)
            heappush(heap,(len(out),serial,out))
            serial+=1
        return heap[0][2]

    def recurse(rem):
        if rem in memo:
            st.hits+=1
            return memo[rem]
        if st.states>=25000: raise OverflowError('states')
        st.states+=1
        pieces=[]
        todo=rem
        while todo:
            seen=0
            front=todo&-todo
            while front:
                step()
                k=front&-front
                seen|=k
                front=(front|near[k.bit_length()-1])&todo&~seen
            pieces.append(seen)
            todo^=seen
        if len(pieces)>1:
            out=product([recurse(p) for p in pieces])
        else:
            step(rem.bit_count())
            v=max(bits(rem),key=lambda i:(near[i]&rem).bit_count())
            u,d=up[v]&rem,down[v]&rem
            out=[]
            def case(ones,zeros,flex):
                if anchor!=None and (ones&~anchor or zeros&anchor): return
                st.options+=1
                step(ones.bit_count())
                gain=sum(gains[i] for i in bits(ones))
                if flex: gain+=min(gains[v],0)
                witness=ones|((ones|flex)<<n)
                for k,(val,num,packed) in enumerate(recurse(rem&~(ones|zeros|flex))):
                    merge(out,k+bool(flex),val+gain,num,packed|witness)
            case(u,0,0)
            case(0,d,0)
            if u&d==1<<v: case(u^(1<<v),d^(1<<v),1<<v)
        if len(out)>1501 or st.labels+len(out)>120000: raise OverflowError('labels')
        st.labels+=len(out)
        assert all(out[i][0]>=out[i+1][0] for i in range(len(out)-1))
        memo[rem]=out
        return out

    return recurse(full&~forbidden)

def shape(profile):
    pareto=[k for k in range(len(profile)) if k==len(profile)-1 or profile[k][0]>profile[k+1][0]]
    hull=[]
    for k in pareto:
        while len(hull)>=2:
            i,j=hull[-2:]
            if (profile[j][0]-profile[i][0])*(k-j)>=(profile[k][0]-profile[j][0])*(j-i): break
            hull.pop()
        hull.append(k)
    return pareto,hull
