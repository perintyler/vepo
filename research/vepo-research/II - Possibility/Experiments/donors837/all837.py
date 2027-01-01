from collections import Counter,defaultdict
from factored_query import bounded
from effect_spectrum import Budget

def put(table,k,b,n,m):
    old=table.get(k)
    if old is None or b<old[0]:table[k]=(b,bounded(n),m)
    elif b==old[0]:table[k]=(b,bounded(n+old[1]),old[2])

from address823 import supports,bits

def solve(z,weight,w):
    clip=None
    needed={p:list(bits(m)) for p,m in supports(z,w).items() if p}

    assert len(weight)==z.size
    k0,b0=len(z.on),sum(weight[j] for j in z.on)
    dk,db=Counter(),Counter()
    for j,s in z.signs.items():
        if s<0:k0+=1;b0+=weight[j]
        dk[abs(s)]+=1 if s>0 else -1
        db[abs(s)]+=weight[j] if s>0 else -weight[j]
    def cost(m):
        w.charge('labels',m.bit_count())
        k=b=0
        while m:
            t=m&-m;m-=t
            j=z.names[t.bit_length()-1]
            k+=dk[j];b+=db[j]
        return k,b
    def prune(table,key='keep'):
        if not table:return ()
        w.charge('order',len(table)*len(table).bit_length())
        if clip:
            W,S=clip
            last=min(table)+W
            cap=min(v[0] for v in table.values())+S
        best=None
        out=[]
        for k in sorted(table):
            b,n,m=table[k]
            if best is None or b<best:
                best=b
                if clip and (k>last or b>cap):
                    w['trim']+=1
                    continue
                out.append((k,b,n,m))
        w.charge(key,len(out),2000000)
        w['peak']=max(w['peak'],len(out))
        return out
    start=[(0,0,1,0)]
    def power(items,step,degrees):
        levels={0:start}
        for a,b in items:
            temp=defaultdict(dict)
            for m,move in [(a,0),(b,step)]:
                l,f=cost(m)
                for d,L in levels.items():
                    w.charge('group',len(L))
                    t=temp[d+move]
                    for k,v,n,r in L:put(t,k+l,v+f,n,m|r)
            levels={d:prune(t,'internal') for d,t in temp.items()}
        return {d:levels[d] for d in degrees}
    uses=Counter(e.proof for p in needed if z.nodes[p][0]!='power' for e in z.nodes[p][1:])
    tabs={0:{0:start}}
    for p in sorted(needed):
        op,x,y=z.nodes[p]
        w.charge('live',1,200000)
        w.charge('states',len(needed[p]),2000000)
        if op=='power':
            tabs[p]=power(x,y,needed[p])
            continue
        if op=='add':
            edges=[(e,tabs.get(e.proof,{}),*cost(e.bits)) for e in (x,y)]
        else:
            assert not (x.shift or y.shift or x.bits or y.bits)
            a,c=tabs[x.proof],tabs[y.proof]
        row=tabs[p]={}
        for d in needed[p]:
            table={}
            if op=='add':
                for e,l,i,j in edges:
                    L=l.get(d-e.shift,())
                    w.charge('extend',len(L))
                    for k,b,n,m in L:put(table,k+i,b+j,n,m|e.bits)
            else:
                for r,_,_ in z.circuit._blocks(x,y,d,w):
                    L,R=a[r],c[d-r]
                    w.charge('pairs',len(L)*len(R))
                    for i,u,f,t in L:
                        for j,v,g,h in R:
                            k,b=i+j,u+v
                            old=table.get(k)
                            if old is None or b<=old[0]:put(table,k,b,f*g,t|h)
            row[d]=prune(table)
        for e in (x,y):
            uses[e.proof]-=1
            if e.proof and not uses[e.proof]:tabs.pop(e.proof,None)
    e=z.root
    l,f=cost(e.bits)
    result={}
    for d,row in tabs[e.proof].items():
        items=result[d+e.shift]=[]
        for k,b,n,m in row:
            w.charge('expand',z.size)
            y=z.expand(m|e.bits)
            assert len(y)==k+k0+l and sum(weight[j] for j in y)==b+b0+f
            items.append((len(y),b+b0+f,n))
    return result

def unsupported(front):
    hull=[]
    for i,(k,b,*_) in enumerate(front):
        while len(hull)>1:
            x,y=front[hull[-2]][:2]
            r,s=front[hull[-1]][:2]
            if (s-y)*(k-r)<=(b-s)*(r-x):break
            hull.pop()
        hull.append(i)
    return sorted(set(range(len(front)))-set(hull))
