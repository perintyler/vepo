from solve243 import *
from itertools import permutations
from pathlib import Path
import hashlib

def pack4(row):
    return bytes(x+16*y for x,y in zip(row[::2],row[1::2]+[0]))

def plan(X,D):
    # Alias donors with exactly equal bytes. Each available header still
    # reconstructs precisely the same synthetic path-to-bytes map.
    n=len(D)
    K=len(D[0])
    F=(n+7)//8
    masks=[sum(1<<i for i,(j,row)in enumerate(zip(X,D))if row[k]!=row[j])for k in range(K)]
    options=[bytes([145])+pack4(X)]
    for a,U in enumerate(masks):
        if not U:options.append(bytes([a]))
        ids=[X[i]for i in range(n)if U>>i&1]
        options.append(bytes([146+a])+U.to_bytes(F,'little')+pack4(ids))
        for b in range(a+1,K):
            if not U&masks[b]:options.append(bytes([158,a*12+b])+U.to_bytes(F,'little'))
    return min(options,key=lambda buf:(len(buf),buf))

def parse(buf,D):
    z=buf[0]
    n=len(D)
    F=(n+7)//8
    if z<12:return [z]*n,None,1
    if z==12:return [None]*n,None,1
    if z<145:
        a,b=divmod(z-13,12)
        assert a<12 and a!=b
        return [b]*n,a,1
    if z==158:
        a,b=divmod(buf[1],12)
        U=int.from_bytes(buf[2:2+F],'little')
        return [b if U>>i&1 else a for i in range(n)],None,2+F
    assert z<=157
    if z==145:a,U,p=0,(1<<n)-1,1
    else:a,U,p=z-146,int.from_bytes(buf[1:1+F],'little'),1+F
    X=[a]*n
    for j,b in enumerate(bits(U)):
        X[b.bit_length()-1]=(buf[p+j//2]>>(4*(j%2)))&15
    return X,None,p+(U.bit_count()+1)//2

def donor(D,X):
    return [v[j]if j!=None else b'' for v,j in zip(D,X)]

def context(D,X,first,keys,mode,U):
    def make(x):
        row=donor(D,x)
        if mode:return b''.join(frame(v)for i,v in enumerate(row)if U>>i&1)
        return stream(dict(zip(keys,row)))
    return (b'' if first is None else make([first]*len(X)))+make(X)

def blind(data,msg):
    keys=sorted(set.union(*(set(d)for d in data)))
    D=[[d.get(p,b'')for d in data]for p in keys]
    mode=msg[0]
    X,first,pos=parse(msg[1:],D)
    pos+=1
    U=0
    if mode:
        assert mode==1
        F=(len(keys)+7)//8
        U=int.from_bytes(msg[pos:pos+F],'little');pos+=F
    z,pos=take(msg,pos)
    assert pos==len(msg)
    raw=decode(z,context(D,X,first,keys,mode,U))
    if not mode:return unpack(raw)
    V=donor(D,X)
    q=0
    for i in range(len(keys)):
        if U>>i&1:V[i],q=take(raw,q)
    assert q==len(raw)
    return {p:v for p,v in zip(keys,V)if v}

def run(data,P,D,B,u,uses,t,T,idx,C,pair,adj):
    assert not set(T)-set(P)
    T={p:v for p,v in T.items()if v}
    K=12
    w=[Work(),Work()]
    seen={}
    def encode_one(code,mode):
        key=code,mode
        if key in seen:return seen[key]
        X,first,z=parse(code,D)
        assert z==len(code)
        header=bytes([mode])+code
        raw=stream(T)
        U=0
        if mode:
            V=donor(D,X)
            U=sum(1<<i for i,p in enumerate(P)if V[i]!=T.get(p,b''))
            header+=U.to_bytes((len(P)+7)//8,'little')
            raw=b''.join(frame(T.get(p,b''))for i,p in enumerate(P)if U>>i&1)
        src=context(D,X,first,P,mode,U)
        msg=header+frame(encode(w[mode],raw,src))
        assert blind(data,msg)==T
        seen[key]=len(msg),code.hex(),len(header),hashlib.sha256(msg).hexdigest()
        return seen[key]
    singles=[bytes([i])for i in range(13)]
    rank=sorted(range(K),key=lambda i:encode_one(singles[i],0)[0])
    near=rank[:4]
    combos=sorted(set(permutations(near,2))|{(2*idx,2*idx+1),(2*idx+1,2*idx)})
    control=singles+[bytes([13+12*a+b])for a,b in combos]
    adapt=control+[plan(row[1],D)for row in [pair,adj]]
    search=Work()
    synthetic=[]
    for j in range(K):
        Q=[[(len(P)+1)*z+int(v[i]!=v[j])for i,z in enumerate(c)] for c,v in zip(C,D)]
        v,X=solve(Q,B,(1<<K)-1,search)
        assert valid(X,u,uses)
        code=plan(X,D)
        assert donor(D,parse(code,D)[0])==donor(D,X)
        synthetic.append(code)
    best=[]
    for mode in range(2):
        row=[min(encode_one(code,mode)for code in M)for M in (control,adapt,synthetic)]
        best.append(row)
    print(t,[[r[0]for r in row]for row in best],len(set(synthetic)),search,dict(w[0]),dict(w[1]),flush=True)
    print('graph',t,json.dumps([best,rank,combos,[c.hex()for c in synthetic],
          [(code.hex(),mode,*z)for (code,mode),z in seen.items()]]))
if __name__=='__main__':
    gold={}
    for line in (Path(__file__).parent.parent/'donors243'/'main.log').read_text().splitlines():
        if line.startswith('graph '):
            _,t,z=line.split(' ',2)
            X,C,pair,adj,single=json.loads(z)
            gold[t]=C,pair,adj
    donors,targets=inputs(sys.argv[1:])
    data=[d for r,d in donors]
    P,D,B,u,uses=generate(data,Work())
    for idx,(t,r,target) in enumerate(targets):run(data,P,D,B,u,uses,t,target,idx,*gold[t])
