from trial174 import *
from collections import defaultdict
EMPTY=((),())
def views(files,w):
    paths=sorted(set().union(*files))
    inputs={p:list(dict.fromkeys(f[p] for f in files if f.get(p))) for p in paths}
    calls=set()
    def hook(p,b,z):
        if p.startswith('crates/vepo-cli/') and files[2].get(p)==b:calls.add(z)
    stats=Counter()
    ids,table=observe(inputs,stats,hook)
    inv={j:z for z,j in ids.items()}
    raw=[{}, {}, {}]
    for j,row in table.items():
        for p,opts in row.items():
            data=dict(zip(inputs[p],opts,strict=True))
            for i,f in enumerate(files):
                if f.get(p) and (v:=data[f[p]])[0]:raw[i][inv[j],p]=v
    known={z for r in raw[:2] for z,p in r}
    both=union(ids[z] for z in known)
    def resolved(r,m):
        return {(z,p):(bag,tuple(inv[j] for j in bits(e&m))) for (z,p),(bag,e) in r.items()}
    queries=sorted(calls&{z for z,p in raw[2]})
    return queries,[resolved(r,both) for r in raw[:2]],resolved(raw[2],-1),stats

def by_name(table):
    out=defaultdict(dict)
    for (z,p),v in table.items():out[z][p]=v
    return out
def reach(rows,q,w):
    stack=list(q)
    visited=set()
    while stack:
        z=stack.pop()
        if z in visited:continue
        visited.add(z)
        for bag,edges in rows.get(z,{}).values():
            w.charge("reach",1+len(edges))
            stack.extend(edges)
    return visited

def book(words):
    keys=sorted(words)
    assert len(keys)<65535
    ids={s:pack('>H',i) for i,s in enumerate(keys)}
    def code(s):return ids[s] if s in ids else b'\xff\xff'+frame(s)
    def get(b,i):
        k=int.from_bytes(b[i:i+2])
        return (keys[k],i+2) if k<65535 else take(b,i+2)
    return code,get
def codec(local,files):
    cn,dn=book({z for r in local for z,p in r})
    cp,dp=book({p.encode() for f in files for p in f})
    def data(v):
        bag,edges=v
        return frame(b''.join(frame(s) for s in bag))+frame(b''.join(cn(z) for z in edges))
    def read(b,i):
        bs,i=take(b,i)
        es,i=take(b,i)
        def unpacked(raw,get):
            j=0
            while j<len(raw):
                v,j=get(raw,j)
                yield v
            assert j==len(raw)
        return (tuple(unpacked(bs,take)),tuple(unpacked(es,dn))),i
    def dicts(keys):
        return [b'']+[b''.join(data(r.get(k,EMPTY)) for k in keys) for r in local]
    def send(w,start,changes,target):
        if not changes:return bytes([start])
        plain=bytearray()
        extra=[]
        for k in changes:
            z,p=k
            v=target.get(k,EMPTY)
            mode=0 if v==EMPTY else 1 if v==local[1-start].get(k) else 2
            plain.extend(cn(z)+cp(p.encode())+bytes([mode]))
            if mode==2:extra.append(k)
        msg=bytes([start])+frame(encode(w,bytes(plain)))
        if extra:msg+=blob(w,b''.join(data(target[k]) for k in extra),dicts(extra))
        return msg
    def receive(msg):
        start=msg[0]
        table=dict(local[start])
        if len(msg)==1:return table
        comp,end=take(msg,1)
        meta=decode(comp)
        i=0
        extra=[]
        while i<len(meta):
            z,i=dn(meta,i)
            p,i=dp(meta,i)
            k=z,p.decode()
            mode=meta[i]
            i+=1
            if mode==0:del table[k]
            elif mode==1:table[k]=local[1-start][k]
            else:assert mode==2;extra.append(k)
        if extra:
            body,end=take(msg,end)
            raw=recover(body,dicts(extra))
            j=0
            for k in extra:table[k],j=read(raw,j)
            assert j==len(raw)
        assert end==len(msg)
        return table
    return send,receive
def evaluate(t,files):
    w=Work()
    queries,local,target,stats=views(files,w)
    send,receive=codec(local,files[:2])
    T=by_name(target)
    keys=sorted(target.keys()|local[0].keys()|local[1].keys())
    lex=common(files[:2])
    lengths={}
    for start,r in enumerate(local):
        diffs=[k for k in keys if r.get(k)!=target.get(k)]
        grouped=defaultdict(list)
        for q in queries:
            seen=reach(T,[q],w)
            w.charge("diff",len(diffs))
            grouped[tuple(k for k in diffs if k[0] in seen)].append(q)
        for changes,qs in grouped.items():
            msg=send(w,start,changes,target)
            decoded=by_name(receive(msg))
            labels=reach(decoded,qs,w)
            assert labels==reach(T,qs,w) and all(decoded.get(z)==T.get(z) for z in labels)
            for q in qs:
                req=request(lex,q.decode())
                assert unrequest(lex,req).encode()==q
                length=61+len(req)+len(msg)
                lengths[q]=min(length,lengths.get(q,length))
        w['groups']+=len(grouped)
    print(t,len(queries),sum(lengths.values()),sum(lengths.values())/len(queries),min(lengths.values()),max(lengths.values()),sum(v==64 for v in lengths.values()),dict(w),stats['parse_flags'],flush=True)
def fixture():
    p='crates/vepo-cli/src/main.rs'
    r={p:b'fn main(){f();} fn f(){g();}'}
    f=[r,r,{**r,'crates/lib/src/lib.rs':b'fn g(){}'}]
    w=Work()
    q,l,t,s=views(f,w)
    send,recv=codec(l,f[:2])
    assert reach(by_name(l[0]),[b'f'],w)=={b'f'}
    k=(b'f',p)
    assert t[k][0]==l[0][k][0] and t[k][1]==(b'g',)
    for patch in ([u for u in t if u[0]==b'g'],[u for u in t if u[0] in (b'f',b'g')]):
        d=by_name(recv(send(w,0,patch,t)))
        assert (b'g' in reach(d,[b'f'],w))==(k in patch)
    print('fixture passed',flush=True)
if __name__=='__main__':
    from itertools import chain
    fixture()
    for t,refs,f in chain(triples(sys.argv[1:3]),triples174(sys.argv[3:])):
        try:evaluate(t,f)
        except OverflowError as er:print(t,'abstain',er,flush=True)
