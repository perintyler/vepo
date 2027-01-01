from fallback167 import *
from codec172 import *
import fallback167
from unittest.mock import patch
def records(files,w):
    names=[]
    def capture(inputs,stats,cb):
        calls=set()
        def hook(p,b,n):
            cb(p,b,n)
            if p.startswith('crates/vepo-cli/') and b==files[2].get(p):calls.add(n)
        ids,table=observe(inputs,stats,hook)
        for name in sorted(calls & ids.keys()):
            for p,row in table[ids[name]].items():
                tar=files[2].get(p)
                if tar and row[inputs[p].index(tar)][0]:
                    names.append(name.decode())
                    break
        return ids,table
    with patch.object(fallback167,'observe',capture):out=derive(files,w)
    assert len(names)==out[2]
    return names,out
def meta(w,obj):return frame(encode(w,json.dumps(obj,separators=(',',':')).encode()))
def readmeta(buf):
    z,i=take(buf,0)
    assert i==len(buf)
    return json.loads(decode(z))
def apply(local,rules,payload):
    src=dict(local[0])
    offset=0
    for p,j in rules:
        if j==0:continue
        if j==1:src[p]=local[1].get(p,b'')
        elif j==2:src[p]=b''
        else:
            assert j==3
            piece,offset=take(payload,offset)
            src[p]=recover(piece,[b'',local[0].get(p,b''),local[1].get(p,b'')])
    assert offset==len(payload)
    return {p:v for p,v in src.items() if v}
def choose(manifest,batch):
    names,rows=readmeta(manifest)
    m=sum(1<<i for i,n in enumerate(names) if n in batch)
    assert m.bit_count()==len(batch)
    plan=[(p,0 if not a&m else 1 if not b&m else how) for p,a,b,how in rows]
    request=sum(1<<i for i,(_,j) in enumerate(plan) if j==3)
    return plan,request.to_bytes((len(plan)+7)//8)
def run(folders):
    for t,refs,files in triples(folders):
        w=Work()
        names,(paths,choices,n,reject,verify,stats)=records(files,w)
        target={p:v for p,v in files[2].items() if v}
        local=files[:2]
        header=b''.join(bytes.fromhex(r) for r in refs)+b'X'
        A,B,T=map(stream,files)
        donors=[b'',A,B,A+B,B+A]
        full=blob(w,T,donors)
        assert unpack(recover(take(full,0)[0],donors))==target
        sync=[]
        rows=[]
        payload={}
        for p,(a,b) in zip(paths,reject,strict=True):
            x,y,z=choices[p]
            code=0 if z==x else 1 if z==y else 2 if not z else 3
            if code==3:payload[p]=blob(w,z,[b'',x,y])
            if code:sync.append([p,code])
            if a:rows.append([p,a,b,code])
        src=meta(w,sync)
        raw=b''.join(payload[p] for p,j in sync if j==3)
        assert apply(local,readmeta(src),raw)==target
        base=len(header)+min(len(full),len(raw)+len(src))
        manifest=meta(w,[names,rows])
        overhead=len(header)+len(manifest)+(len(rows)+7)//8
        terms=[(len(payload[p]),a,b) for p,a,b,j in rows if j==3]
        bills=polynomial(n,terms)
        print(t,version(),n,len(paths),'base',len(header)+len(full),len(header)+len(raw)+len(src),base,'overhead',overhead,'prices',[round(overhead+bills[k]/comb(n,k),2) for k in [1,10,n]],flush=True)
        rng=Random(17201)
        samples=Counter()
        for k in [1,10,n]:
            runs=8 if k<n else 1
            for _ in range(runs):
                batch=sorted(rng.sample(names,k))
                plan,request=choose(manifest,batch)
                body=b''.join(payload[p] for i,(p,a,b,c) in enumerate(rows) if int.from_bytes(request)>>i&1)
                decoded=apply(local,plan,body)
                m=sum(1<<names.index(q) for q in batch)
                arms=[choices[p].index(decoded.get(p,b'')) for p in paths]
                verify(m,arms)
                assert len(body)==cost(m,terms)
                # Producer-side plan with requested spelling list in lieu of index transfer.
                req=meta(w,batch)
                assert readmeta(req)==batch
                reply=meta(w,[(p,j) for p,j in plan if j])
                assert apply(local,readmeta(reply),body)==decoded
                samples[k]+=len(header)+len(req)+len(reply)+len(body)
                samples[-k]+=overhead+len(body)
            print('sample',k,runs,samples[k]/runs,samples[-k]/runs,flush=True)
        print('work',t,dict(w),flush=True)
if __name__=='__main__':run(sys.argv[1:])
