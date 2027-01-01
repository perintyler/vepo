from fold566 import *
from budget_frontier import certify
from struct import pack
def trace():
    T,P,cap,N=data()
    w=Work()
    rows=merge5(T,P,cap,w,66597,'big')
    checks=certify(rows,P,cap,66597)
    start=max(i for i,row in enumerate(rows) if row[0]<=0)
    print(checks,dict(w))
    return rows[start:],P,N

def to_columns(rows,x,w):
    m=len(rows)
    n=(m+7)//8
    w.charge('storage',len(x)*n)
    buffers={}
    last=0
    sizes=Counter()
    for k,(_,_,_,y,_) in enumerate(rows):
        change=last^y
        sizes[change.bit_count()]+=1
        w.charge('transitions',change.bit_count())
        for i in bits(change):
            if i not in buffers:buffers[i]=bytearray(n)
            buffers[i][k//8]|=1<<(k%8)
        last=y
    all_mask=(1<<m)-1
    out={TRUE:all_mask}
    assert buffers.keys()<=x.keys()
    for i,v in x.items():
        a=0
        if i in buffers:
            a=int.from_bytes(buffers[i],'little')
            k=1
            while k<m:
                w.charge('prefix_words',2*((m+63)//64))
                a^=(a<<k)&all_mask
                k*=2
        out[i]=all_mask^a if v else a
    print('movement',sum(k*v for k,v in sizes.items()),max(sizes),len(buffers),sizes.most_common(6))
    return out

def sign(cols,i):return cols[abs(i)] if i>0 else cols[TRUE]^cols[-i]
def check_columns(C,cols,w):
    m=cols[TRUE]
    for row in C:
        v=0
        w.charge('clause_words',((m.bit_length()+63)//64)*(len(row)+sum(i<0 for i in row)))
        for i in row:v|=sign(cols,i)
        assert v==m

def audit(rows,P,N):
    p,r,z,N1,dual,c,d=init()
    assert N==N1 and P==N*r.lines[81][0]
    w=Work()
    x=r.model(z,w)
    cols=to_columns(rows,x,w)
    check_columns(p.clauses,cols,w)
    m=len(rows)
    starts=[[] for _ in rows]
    paths=defaultdict(list)
    size=0
    full=cols[TRUE]
    for j,(path,k,u,g,b,v) in enumerate(p.chunks):
        w.charge('label_words',6*((m+63)//64))
        a=sign(cols,u)&sign(cols,g)
        paths[path].append((k,a,b))
        size+=b*a.bit_count()
        base=r.target[j]^bool(z>>j&1)
        changes=(a^((a<<1)&full))^int(base)
        w.charge('label_flips',changes.bit_count())
        buf=changes.to_bytes((m+7)//8,'little')
        w.charge('change_bytes',len(buf))
        for off,value in enumerate(buf):
            if value:
                for bit in bits(value):starts[off*8+bit].append(j)
    state=0
    value=weight=0
    for k,changes in enumerate(starts):
        for j in changes:
            s=-1 if state>>j&1 else 1
            value+=s*c[j]
            weight+=s*d[j]
            state^=1<<j
        assert (weight,value)==rows[k][:2]
    print('scope',m,len(paths),size,dict(w))
    return p,r,z,rows,paths,full,w

if __name__=='__main__':
    A,P,N=trace()
    audit(A,P,N)
