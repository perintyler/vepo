from bills167 import *
def terms(rows):
    c=Counter()
    for v,a,b in rows:
        if v*a*b==0:continue
        if not a&~b:b=a
        if not b&~a:a=b
        c[min(a,b),max(a,b)]+=v
    return tuple((v,a,b) for (a,b),v in sorted(c.items()))
def groups(n,R):
    ids=Counter()
    for i in bits((1<<n)-1):
        k=tuple((bool(i&a),bool(i&b)) for v,a,b in R)
        ids[k]|=i
    return sorted(ids.values(),key=lambda j:(-sum(bool(j&(a|b)) for v,a,b in R),-j.bit_count(),j))
def restrict(R,i,take,w):
    new=[]
    paid=0
    w.charge('term',len(R))
    for v,a,b in R:
        A,B=bool(i&a and take),bool(i&b and take)
        a&=~i
        b&=~i
        if A and B:paid+=v
        elif A:new.append((v,b,b))
        elif B:new.append((v,a,a))
        else:new.append((v,a,b))
    return paid,terms(new)
def compile_cost(n,rows,w):
    R=terms(rows)
    Q=groups(n,R)
    layer={R:0}
    out=[]
    for i in Q:
        w.charge('states',len(layer),200000)
        nxt={}
        edges=[]
        for key in layer:
            children=[]
            for take in (False,True):
                c,r=restrict(key,i,take,w)
                children.append((c,nxt.setdefault(r,len(nxt))))
            edges.append(children)
        layer=nxt
        out.append((i,edges))
    assert layer=={():0}
    return out
def ranks(out,w):
    values=[[(0,1,0)]]
    for i,edges in reversed(out):
        h=i.bit_count()
        add=list(bits(i))
        subset=0
        choices=[]
        for k,j in enumerate(add,1):
            subset|=j
            choices.append((comb(h,k),subset))
        size=len(values[0])+h
        w.charge('card',size*len(edges),1000000)
        nxt=[]
        for (z,a),(v,b) in edges:
            assert z==0
            table=values[a]+[None]*h
            w.charge('convolution',len(values[b])*h)
            for k,(cost,count,mask) in enumerate(values[b]):
                val=v+cost
                for j,(ways,q) in enumerate(choices,k+1):
                    if table[j] is None or val<table[j][0]:table[j]=val,count*ways,mask|q
                    elif table[j][0]==val:
                        x,y,m=table[j]
                        table[j]=x,y+count*ways,m
            nxt.append(table)
        values=nxt
    return values[0]
def hist(out,w):
    cur=[{0:1}]
    for i,edges in reversed(out):
        mult=(1<<i.bit_count())-1
        layer=[]
        size=0
        for (z,a),(v,b) in edges:
            row=cur[a].copy()
            w.charge('hist',len(row)+len(cur[b]))
            for cost,k in cur[b].items():row[cost+v]=row.get(cost+v,0)+k*mult
            size+=len(row)
            if size>1000000:raise OverflowError('distribution')
            layer.append(row)
        w['peak']=max(w['peak'],size)
        cur=layer
    return cur[0]
def inspect(n,rows,w):
    out=compile_cost(n,rows,w)
    L=ranks(out,w)
    assert all(m.bit_count()==k and cost(m,rows)==v for k,(v,num,m) in enumerate(L))
    H=hist(out,w)
    assert sum(H.values())==1<<n and sum(v*c for v,c in H.items())==sum(polynomial(n,rows))
    return out,L,H
def run():
    for tag,n,paths,rows in graphs():
        w=Work()
        try:
            out,L,H=inspect(n,rows,w)
            def capacity(f):return max(k for k,(v,c,m) in enumerate(L) if v*100<=f*L[-1][0])
            print(tag,len(out),len(H),[(f,capacity(f),L[capacity(f)][0],L[capacity(f)][1].bit_length()) for f in (0,10,25,50,75,90)],dict(w),flush=True)
        except OverflowError as ex:print(tag,ex,dict(w),flush=True)
if __name__=='__main__':run()
