from wire172 import *
import re
def common(local):
    return sorted({m.decode() for f in local for p,v in f.items() if p.startswith("crates/vepo-cli/") for m in re.findall(rb'\b([a-zA-Z_]\w*)\s*\(',v)})
def size8(n):return (n+7)//8
def paths_extra(local,paths):return sorted(set(paths)-local[0].keys()-local[1].keys())
def paths_all(local,extra):return sorted(local[0].keys()|local[1].keys()|set(extra))
def layout(w,local,paths,codes):
    return frame(encode(w,frame(json.dumps(paths_extra(local,paths)).encode())+bytes(codes)))
def unlayout(local,msg):
    s,i=take(msg,0)
    assert i==len(msg)
    raw=decode(s)
    extra,k=take(raw,0)
    paths=paths_all(local,json.loads(extra))
    assert len(raw)-k==len(paths)
    return paths,raw[k:]
def index(w,local,paths,codes,rejections,names):
    lex=common(local)
    literals=sorted(set(names)-set(lex))
    header=frame(json.dumps([paths_extra(local,paths),literals]).encode())
    nm=set(names)
    avail=sum(1<<i for i,z in enumerate(lex) if z in nm)
    modes=[]
    masks=[]
    for code,(a,b) in zip(codes,rejections):
        if code!=3:modes.append(code)
        elif not a:modes.append(0)
        elif not b:modes.append(1)
        elif not a&~b:
            modes.append(4)
            masks.append(a)
        elif not b&~a:
            modes.append(5)
            masks.append(b)
        else:
            modes.append(6)
            masks.extend([a,b])
    body=header+avail.to_bytes(size8(len(lex)))+bytes(modes)
    body+=b''.join(x.to_bytes(size8(len(names))) for x in masks)
    return frame(encode(w,body))
def readindex(local,buf):
    comp,k=take(buf,0)
    assert k==len(buf)
    raw=decode(comp)
    header,i=take(raw,0)
    extra,literals=json.loads(header)
    lex=common(local)
    paths=paths_all(local,extra)
    k=i+size8(len(lex))
    avail=int.from_bytes(raw[i:k])
    names=sorted(literals+[s for j,s in enumerate(lex) if avail>>j&1])
    i=k+len(paths)
    rows=[]
    for code in raw[k:i]:
        masks=[]
        for j in range(int(code>=4)+int(code==6)):
            end=i+size8(len(names))
            masks.append(int.from_bytes(raw[i:end]))
            i=end
        rows.append((code,*masks))
    assert i==len(raw)
    return paths,names,rows
def pick(rows,x):
    def select(v):
        if v[0]<4:return v[0]
        if v[0]<=5:return 3 if v[1]&x else v[0]-4
        return 0 if not x&v[1] else 1 if not x&v[2] else 3
    return bytes(map(select,rows))
def request(lex,z):
    if z in lex:return pack('>H',lex.index(z))
    return b'\xff\xff'+frame(z.encode())
def unrequest(lex,r):
    i=int.from_bytes(r[:2])
    return lex[i] if i!=65535 else take(r,2)[0].decode()
def run(folders):
    for t,refs,files in triples(folders):
        w=Work()
        names,(paths,choices,n,reject,verify,stats)=records(files,w)
        old,new,target=files
        local=files[:2]
        target={p:v for p,v in target.items() if v}
        header=61
        A,B,T=map(stream,files)
        donors=[b'',A,B,A+B,B+A]
        full=blob(w,T,donors)
        assert unpack(recover(take(full,0)[0],donors))==target
        codes=[]
        frames={}
        for p in paths:
            x,y,z=choices[p]
            code=0 if z==x else 1 if z==y else 2 if not z else 3
            codes.append(code)
            if code==3:frames[p]=blob(w,z,[b'',x,y])
        msg=layout(w,local,paths,codes)
        p0,m0=unlayout(local,msg)
        body=b''.join(frames[p] for p,j in zip(p0,m0) if j==3)
        assert apply(local,zip(p0,m0),body)==target
        base=header+min(len(full),len(msg)+len(body))
        manifest=index(w,local,paths,codes,reject,names)
        P,N,rows=readindex(local,manifest)
        assert P==paths and N==names
        targets=[p for p,v in zip(P,rows) if v[0]>=4]
        terms=[(len(frames[p]),a,b) for p,(a,b) in zip(paths,reject) if p in frames]
        costs=polynomial(n,terms)
        overhead=header+len(manifest)+size8(len(targets))
        prices=[round(overhead+costs[k]/comb(n,k),2) for k in [1,10,n]]
        print(t,'full',header+len(full),header+len(msg)+len(body),base,'manifest',overhead,'means',prices,flush=True)
        lex=common(local)
        assert len(lex)<65535
        seen={}
        total=0
        misses=0
        for i,z in enumerate(N):
            r=request(lex,z)
            if len(r)>2:misses+=1
            name=unrequest(lex,r)
            assert name==z
            mode=pick(rows,1<<i)
            # Producer rule constructed independently from the unreduced tables.
            q=names.index(name)
            def choose(code,a,b):
                if code!=3:return code
                if not b&~a and a!=b:return 3 if b>>q&1 else 1
                return 0 if not a>>q&1 else 1 if not b>>q&1 else 3
            server=bytes(choose(c,a,b) for c,(a,b) in zip(codes,reject))
            assert mode==server
            if mode not in seen:seen[mode]=[0,0,0]
            seen[mode][0]|=1<<i
            seen[mode][1]+=1
            seen[mode][2]+=len(r)
        for mode,(queries,num,req) in seen.items():
            response=layout(w,local,paths,mode)
            paths1,codes1=unlayout(local,response)
            assert paths1==P and codes1==mode
            requestbits=sum(1<<j for j,p in enumerate(targets) if mode[P.index(p)]==3)
            bitmap=requestbits.to_bytes(size8(len(targets)))
            body=b''.join(frames[p] for j,p in enumerate(targets) if int.from_bytes(bitmap)>>j&1)
            w.charge('decoded',sum(len(choices[p][2]) for p,j in zip(paths,mode) if j==3),256*1024**2)
            decoded=apply(local,zip(P,mode),body)
            arms=[choices[p].index(decoded.get(p,b'')) for p in paths]
            verify(queries,arms)
            assert cost(queries,terms)==len(body)
            total+=num*(header+len(response)+len(body))+req
        print('producer',t,'lex',len(lex),'exceptions',misses,'plans',len(seen),'mean',total/n,'saving',1-total/n/base,dict(w),flush=True)
if __name__=='__main__':run(sys.argv[1:])
