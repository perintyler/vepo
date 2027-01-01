from multi243 import *
from codec172 import encode,decode,frame,take,stream,unpack,version

def solve(C,B,S,w):
    order=[sorted(range(len(row)),key=lambda j:(row[j],j)) for row in C]
    def best(i,m):return next(j for j in order[i]if m>>j&1)
    def propagate(D):
        dirty=True
        while dirty:
            dirty=False
            for b in B:
                w.charge('prop',len(b))
                free=[]
                for i,m in b:
                    if not D[i]&m:break
                    if D[i]&~m:free.append((i,m))
                else:
                    if not free:return False
                    if len(free)==1:
                        i,m=free[0];D[i]&=~m
                        dirty=True
        return True
    def score(X):return sum(row[j]for row,j in zip(C,X))
    incumbent=min((score([j]*len(C)),[j]*len(C))for j in range(len(C[0]))if S>>j&1)
    stack=[[S]*len(C)]
    while stack:
        D=stack.pop()
        w.charge('states',1,200000)
        if not propagate(D):continue
        X=[best(i,m)for i,m in enumerate(D)]
        z=score(X)
        if z>=incumbent[0]:continue
        bad=None
        for b in B:
            w.charge('probe',len(b))
            if all(m>>X[i]&1 for i,m in b):
                repairs=[(C[i][best(i,D[i]&~m)]-C[i][X[i]],i,m)for i,m in b if D[i]&~m]
                rank=(min(repairs)[0],sum(c for c,i,m in repairs))
                if not bad or rank>bad[0]:bad=(rank,repairs)
        if not bad:
            incumbent=z,X
            continue
        if z+bad[0][0]>=incumbent[0]:continue
        choices=[]
        for c,i,m in sorted(bad[1]):
            if z+c<incumbent[0]:
                Q=D.copy();Q[i]&=~m
                choices.append(Q)
            D[i]&=m
        stack.extend(choices[::-1])
        assert len(stack)*len(C)<200000
    return incumbent

def run(data,paths,D,B,u,uses,t,r,target,index):
    w=Work()
    target={p:b for p,b in target.items()if b}
    extras=sorted(set(target)-set(paths))
    assert not extras or len(extras)<50
    meta=frame(json.dumps(extras).encode())if extras else frame(b'')
    body=b''.join(frame(encode(w,target[p]))for p in extras)
    def packet(src,v):
        if src==v:return 0,b''
        if not v:return 1,b''
        return min(((tag,frame(encode(w,v,x)))for tag,x in enumerate((b'',src),2)),key=lambda q:len(q[1]))
    rows=[]
    for path,versions in zip(paths,D):
        pieces={src:packet(src,target.get(path,b'')) for src in dict.fromkeys(versions)}
        opts=[pieces[x]for x in versions]
        rows.append(opts)
        for src,(mode,buf) in pieces.items():
            if mode>1:
                val,end=take(buf,0)
                assert end==len(buf) and decode(val,b'' if mode==2 else src)==target[path]
    C=[[len(buf)for tag,buf in opts] for opts in rows]
    def send(X):
        header=bytes((4*j+rows[i][j][0])for i,j in enumerate(X))
        msg=meta+header+body+b''.join(row[j][1]for row,j in zip(rows,X))
        raw,p=take(msg,0)
        names=json.loads(raw)if raw else []
        codes=msg[p:p+len(paths)]
        p+=len(paths)
        received={}
        for path in names:
            frame0,p=take(msg,p);received[path]=decode(frame0)
        for i,key in enumerate(paths):
            j,mode=divmod(codes[i],4)
            src=D[i][j]
            if mode>1:
                frame0,p=take(msg,p)
                v=decode(frame0,b'' if mode==2 else src)
            else:v=src if mode==0 else b''
            if v:received[key]=v
        assert p==len(msg)and received==target
        return p
    overhead=len(paths)+len(meta)+len(body)
    K=len(data)
    single=min((send([j]*len(C)),j)for j in range(K))
    plain=sum(map(min,C))+overhead
    wa,wb=Work(),Work()
    v,X=solve(C,B,(1<<K)-1,wa)
    assert valid(X,u,uses)and not violation(X,B)
    exact=send(X)
    assert exact==v+overhead
    pairs={}
    for i,j in combinations(range(K),2):
        a,Y=solve(C,B,(1<<i)|(1<<j),wb)
        assert not violation(Y,B)
        pairs[i,j]=a+overhead,Y
    adj=pairs[index*2,index*2+1]
    pair=min(pairs.values())
    assert pair[0]==send(pair[1])and adj[0]==send(adj[1])
    assert plain<=exact<=pair[0]<=single[0]
    T=stream(target)
    files=list(map(stream,data))
    pool=[b'',*files,files[index*2]+files[index*2+1],files[index*2+1]+files[index*2]]
    size=10**12
    for src in pool:
        piece=encode(w,T,src)
        assert unpack(decode(piece,src))==target
        size=min(size,1+len(frame(piece)))
    print(t,plain,exact,pair[0],adj[0],single[0],size,overhead,len(set(X)),dict(wa),dict(wb),dict(w),flush=True)
    print('graph',t,json.dumps([X,C,pair,adj,single]))
if __name__=='__main__':
    donors,targets=inputs(sys.argv[1:])
    data=[d for r,d in donors]
    paths,D,B,u,uses=generate(data,Work())
    print(version())
    for index,(t,r,target)in enumerate(targets):run(data,paths,D,B,u,uses,t,r,target,index)
