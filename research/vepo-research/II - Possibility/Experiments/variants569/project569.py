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
    return p,r,z,rows,paths,full,w,starts

def partition(F,paths,starts,w):
    # Ragged run-length representation keyed by the exact local presence pattern.
    codes={path:0 for path in paths}
    tracks={path:[] for path in paths}
    ids={path:{} for path in paths}
    for k,changes in enumerate(starts):
        touched=set()
        if not k:
            for path,L in paths.items():
                codes[path]=sum(1<<t for t,a,b in L if a&1)
            touched=set(paths)
        else:
            for j in changes:
                p,t,*_=F[j]
                codes[p]^=1<<t
                touched.add(p)
        for path in sorted(touched):
            w.charge('events',1,400000)
            key=ids[path].setdefault(codes[path],len(ids[path]))
            tracks[path].append((k,key))
    return [(p,list(ids[p]),tracks[p]) for p in sorted(paths)]

def project():
    rows,P,N=trace()
    p,r,z,_,paths,full,w,starts=audit(rows,P,N)
    manifest=partition(p.chunks,paths,starts,w)
    S=dict(zip(p.a.atlas.paths,p.a.atlas.streams))
    estimates=[]
    for path,patterns,events in manifest:
        n=sum(sum(len(S[path][t][1]) for t in bits(mask)) for mask in patterns)
        estimates.append((len(patterns),n,len(events),path))
    print('estimates',[sum(q) for q in zip(*(x[:3] for x in estimates))])
    print('top',sorted(estimates,reverse=True)[:5],sorted(estimates,key=lambda x:-x[1])[:5])
    print('empty',sum(0 in patterns for p,patterns,events in manifest))
    print('json',json.dumps([manifest,[h for h,c,n,y,g in rows]],separators=(',',':')))
    return p,r,z,rows,manifest

def direct(p,r,z,rows,manifest):
    x=r.model(z,Work())
    S=dict(zip(p.a.atlas.paths,p.a.atlas.streams))
    w=Work()
    for k in [0,len(rows)//2,len(rows)-1]:
        h,c,n,y,g=rows[k]
        a={i:t^bool(y>>i&1) for i,t in x.items()}
        m=sum(1<<i for i,t in enumerate(labels(p.chunks,a)) if t!=r.target[i])
        assert r.model(m,w)==a
        full=lift(p.a.atlas,{i:a[i] for i in p.a.source},p.a.archive)
        image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),w)
        for path,patterns,events in manifest:
            idx=bisect_right(events,(k,len(patterns)))-1
            buf=b''.join(S[path][t][1] for t in bits(patterns[events[idx][1]]))
            w.charge('sample',len(buf))
            assert buf==image.get(path,b'')
        print('sample',k,h,fingerprint(image))
if __name__=='__main__':direct(*project())
