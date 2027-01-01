from back import *
from random import Random

def data(tag):
    n,nodes,matrix,counts,r=json.loads((base/'back89'/(tag+'.json')).read_bytes())
    d=Back(n)
    d.node=nodes
    d.unique={tuple(q):i for i,q in enumerate(nodes) if i>=2}
    return d,matrix,counts,r

def reqs(d,matrix,r):
    a=matrix[r]
    H=sum(1<<i for i,x in enumerate(a) if x==1)
    groups=Counter()
    q=[]
    for b in matrix:
        E=sum(1<<i for i,(x,y) in enumerate(zip(a,b)) if y and x!=1 and x!=y and d.op(x,y,False)!=y)
        P=sum(1<<i for i,y in enumerate(b) if y)
        F=H&~P
        q.append((E,F,P))
        if E:groups[E,F]+=1
    return H,q,groups

def ok(E,F,rows,w):
    pivots={}
    for j in bits(E):
        v=F&rows[j]
        while v:
            w['pivots']+=1
            if w['pivots']>25000000:raise OverflowError
            p=v.bit_length()
            if p not in pivots:
                pivots[p]=v
                break
            v^=pivots[p]
        else:return False
    return True

def design(H,groups,w):
    groups=sorted(groups,key=lambda pair:(pair[1].bit_count()-pair[0].bit_count(),pair))
    keys=sorted({b for E,F in groups for b in bits(E)})
    if any(e.bit_count()>f.bit_count() for e,f in groups):return
    rng=Random(9001)
    for _ in range(1000):
        rows={b:rng.getrandbits(H.bit_length())&H for b in keys}
        w['designs']+=1
        if all(ok(e,f,rows,w) for e,f in groups):return rows

def run(tag,folder):
    d,matrix,counts,r=data(tag)
    H,q,g=reqs(d,matrix,r)
    print(tag,'mandatory',H.bit_count(),'req',len(g),'apply',d.stats())
    # For any fixed B trace, expected hits under uniform independent A extensions
    # = 2^-|B trace| * E[2^|A trace| given B trace].
    # If 2^(h-w) >= bit_length(total), exp(-2^(h-w))*total < 1.
    total=sum(c for c,(e,f,p) in zip(counts,q) if e)
    gap=min(H.bit_count()-p.bit_count() for e,f,p in q if e)
    print('iid',gap,total.bit_length(),gap>=0 and 1<<gap>=total.bit_length())
    print('sizes',Counter((e.bit_count(),f.bit_count()) for e,f in g).most_common(12))
    bad=[i for i,(e,f,p) in enumerate(q) if e.bit_count()>f.bit_count()]
    graph,names,_=inputs(base/'moment88',tag)
    print('impossible',len(bad),[(names[i][0],q[i][0].bit_count(),q[i][1].bit_count()) for i in bad[:5]])
    w=Counter()
    rows=design(H,g,w)
    print('designed',rows is not None,w,flush=True)
    (folder/(tag+'.json')).write_text(json.dumps([H,q,rows]))
if __name__=='__main__':
    for tag in ['604','513','615','402']:run(tag,Path(sys.argv[1]))
