from pathlib import Path
import hashlib
previous=(Path(__file__).parent.parent/'range95/test.py').read_bytes()
assert hashlib.sha256(previous).hexdigest()=='36a1be828885cb19d90726ae4f6132ba5cffbef1c4b9fc55cdb4f844b0fa2aec'
core=previous.decode().split('def run(label')[0]
exec(core)
plain=period
class Tiles:
    def __init__(self,t,D,limit):
        self.t=t
        self.d=D
        self.cap=limit
        self.raw={}
        self.done={}
        self.phase=0
        self.audit=set()
    def lookup(self,table,i,kind,fill):
        C[kind+'req']+=1
        key=i%self.cap if self.cap else i
        if key in table and table[key][0]==i:return table[key][1]
        C[kind+'loads']+=1
        proof=(self.phase,kind,i)
        assert proof not in self.audit
        self.audit.add(proof)
        if key in table:C[kind+'evict']+=1
        result=fill(i)
        table[key]=(i,result)
        return result
    def page(self,i):
        d=self.d
        return spanread(self.t,i*d,min(self.t.n,i*d+d))
    def slice(self,table,a,b,kind,fill):
        d=self.d
        for i in range(a//d,(b+d-1)//d):
            u=self.lookup(table,i,kind,fill)
            yield u[max(0,a-i*d):b-i*d]
    def decode(self,i):
        a=i*self.d
        b=min(a+self.d,self.t.n)
        l=max(0,a-63)
        r=min(b+63,self.t.n)
        x=b''.join(self.slice(self.raw,l,r,'data',self.page))
        C['decoded']+=len(x)
        return list(parts(x))[a-l:b-l]
    def emit(self,t,a,b):
        assert t is self.t
        if a==b:return b''
        return b''.join(b''.join(x) for x in self.slice(self.done,a,b,'output',self.decode))
body=core[core.index('def after(t'):core.index('def states(')]
body=body.replace('after(t,','cachedafter(cache,t,').replace('def period(t,','def tiled(cache,t,').replace('spanemit(t,','cache.emit(t,').replace('    r=H\n','    cache.phase=1\n    r=H\n')
exec(body)
total=Counter()
def run(label,s,queries):
    roots=[pieces(s)]
    for j,(parent,l,h,d) in enumerate(queries):
        t=roots[parent]
        C.clear()
        z,exp=plain(t,l,h,d)
        raw=C['raw']
        roots.append(z)
        output,flags,_=project(z)
        target,pos=oracle(s,flags)
        assert output==s and exp==ok(target[pos[l]:pos[h]],d)
        total['reference']+=len(s)
        row=[]
        for D in (32,128,512,2048):
            bounded=6+(128*W+126+D-1)//D
            for cap in (bounded,None):
                cache=Tiles(t,D,cap)
                C.clear()
                got,val=tiled(cache,t,l,h,d)
                assert val==exp and project(got)[:2]==(s,flags)
                states(got)
                assert C['raw']<=2*len(s)
                assert not cap or max(len(cache.raw),len(cache.done))<=cap
                total.update(queries=1,raw=C['raw'],decoded=C['decoded'])
                if cap:
                    row.append((D,C['raw'],C['decoded'],C['datareq']+C['outputreq'],len(cache.raw),len(cache.done),C['dataevict']+C['outputevict']))
                else:
                    assert C['raw']<=row[-1][1]
                    row[-1]+=(C['raw'],)
        if j<3:print(label,j,l,h,d,exp,raw,row)
for name,s,p in [('literal',b' '*32768,1),('marker',(b'q'+b'_'*62+b' ')*512,3),('defect',b'a'*16001+b'b'+b'a'*16766,1)]:
    run(name,s,[(0,0,len(s),p),(1,0,len(s),p),(1,54,len(s)-17,2*p),(1,257,275,3)])
rng=random.Random(9601)
for k in range(3):
    s=b''.join(b'q'+b'A'*rng.randint(1,62)+b' ' for _ in range(220))
    if k==1:s=s[:2011]+b'.'+s[2012:]
    Q=[]
    for i in range(20):
        a=rng.randrange(len(s))
        b=rng.randint(a,len(s))
        Q.append((rng.randrange(i+1),a,b,3*rng.randint(1,10)))
    run('mixed'+str(k),s,Q)
print(dict(total))
assert total['queries']<=6000 and total['reference']*9<=18000000
