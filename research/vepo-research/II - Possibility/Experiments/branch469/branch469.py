from dual468 import inputs,Work,data,bits,Path
from collections import Counter
import json

def proof(rows,W,target,L):
    L.charge("states",1,200000)
    if target<=0:return []
    if not rows:return None
    order=sorted(rows,key=lambda m:(m.bit_count(),m))
    if not order[0]:return [[rows[0],target]]
    price=[]
    remaining=W.copy()
    bound=0
    for m in order:
        L.charge("prices",m.bit_count())
        v=min(remaining[i] for i in bits(m))
        if v:
            for i in bits(m):remaining[i]-=v
            price.append([rows[m],v])
            bound+=v
            if bound>=target:
                L.charge("records",len(price),2000000)
                return price
    # Branch on a frequent member of one short unsatisfied clause.
    size=order[0].bit_count()
    trial=0
    for m in order:
        if m.bit_count()>size:break
        trial|=m
    L.charge("votes",len(order)*trial.bit_count())
    b=max(bits(trial),key=lambda i:(sum(bool(i&m) for m in order),-W[i]))
    left=proof({m:x for m,x in rows.items() if not m&b},W,target-W[b],L)
    if left is None:return None
    right=proof({m&~b:x for m,x in rows.items()},W,target,L)
    if right is None:return None
    return [b.bit_length()-1,left,right]

def build(t,masks,curve,L):
    weights={1<<i:sum(2**(p&t.optional).bit_count() for p in col.values() if p&(t.optional|t.fixed)) for i,col in enumerate(t.columns)}
    regret={}
    for x in masks:
        L.charge("reprice",sum(map(len,t.roots)))
        c=[sum(u[x&m] for m,u in T) for T in t.roots]
        v=min(c)
        regret[x]=[z-v for z in c]
    out=[]
    top=99
    for start,opt,_,_ in reversed(curve):
        L.charge("clauses",t.n*len(masks))
        rows={sum(1<<i for i,r in enumerate(c) if r<=top):x for x,c in regret.items()}
        p=proof(rows,weights,opt,L)
        if p is None:raise ValueError(t.n,top,opt)
        out.append([top,opt,p])
        top=start-1
    return out

def main():
    masks,curve,target=inputs()
    ts,W=data()
    L=Work()
    cert={}
    try:
        for n,t in ts.items():
            cert[n]=build(t,masks[n],curve[n],L)
            print("length",n,L["states"],L["records"],flush=True)
        print("proof",json.dumps(cert,separators=(',',':')))
    finally:print(n,dict(W),dict(L))
if __name__=="__main__":main()
