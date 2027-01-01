from grade720 import *
from control719 import check

def atom(f):
    return (1,f,f,1)

def times(a,b):
    if not a or not b:return None
    u,s,v,w=a
    t,h,r,x=b
    return u*t,s*t+h*u,v+r,w*x

def combine(a,b,hidden):
    if not a:return b
    if not b:return a
    if hidden:
        assert a[0]==b[0]==1
        return min(a,b)
    u,s,v,w=a
    t,h,r,x=b
    return u+t,s+h,min(v,r),w*(v<=r)+x*(v>=r)

def dense(a,yes=set(),no=set()):
    if a.bad or yes&no or no&a.on or not yes<=a.channels.keys()|a.on:return None
    seq,width,cells,boundary,_=order(a)
    if cells>2000000 or max(width)>18:raise OverflowError("size")
    w=Work()
    clauses=defaultdict(list)
    factors=defaultdict(list)
    pos={i:j for j,i in enumerate(seq)}
    head=lambda scope:min(scope,key=pos.__getitem__)
    for c in a.rows:
        p=sum(1<<i for i in c if i>0)
        q=sum(1<<-i for i in c if i<0)
        clauses[head(map(abs,c))].append((p,q))
    fixed=set()
    for j,i in a.channels.items():
        if j in yes:fixed.add(i)
        if j in no:fixed.add(-i)
    result=atom(a.base)
    for i in seq:
        bit=1<<i
        scope=0
        for p,q in clauses[i]:scope|=p|q
        for mask,f in factors[i]:scope|=mask
        tail=scope&~bit
        w.charge("rows",2<<tail.bit_count(),2000000)
        values={}
        rest=tail
        while True:
            acc=None
            for t in (-i,i):
                m=rest|(bit if t>0 else 0)
                w.charge("lookups",len(clauses[i])+len(factors[i])+1)
                if -t in fixed or any(not ((p&m)|(q&~m)) for p,q in clauses[i]):continue
                item=atom(a.cost[t])
                for mask,f in factors[i]:
                    item=times(item,f[m&mask])
                acc=combine(acc,item,i not in a.visible)
            values[rest]=acc
            if not rest:break
            rest=(rest-1)&tail
        if tail:factors[head(ids(tail))].append((tail,values))
        else:result=times(result,values[0])
        del factors[i]
    assert cells==w['rows']
    return result

if __name__=='__main__':
    for key,args in cases():
        a=Form(args)
        try:t=dense(a)
        except OverflowError as e:
            print("unknown",key,str(e))
            continue
        ix=Full(args)
        ix.compile()
        ix.domains()
        assert t==check(ix,set(),set())
        print("match",key,t)
