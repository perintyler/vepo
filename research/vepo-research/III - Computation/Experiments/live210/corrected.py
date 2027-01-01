import sys,subprocess,hashlib
from pathlib import Path
from collections import defaultdict
root=Path(sys.argv[5])
assert hashlib.sha256((root/'probe').read_bytes()).hexdigest()=='5a1aaf7ca9994d7177a425c031d0c6394f9c28d7d7fe1859f19ac230298462a6'
raw=subprocess.check_output([root/'probe','columns'])
head,*lines=raw.splitlines()
n,m,cap=map(int,head.split())
print('columns',n,m,cap,hashlib.sha256(raw).hexdigest())
assert m==len(lines)==95 and n==1425 and cap==1
groups=defaultdict(list)
cols={}
for i,line in enumerate(lines):
    j,meta,*col=map(int,line.split())
    assert i==j and len(col)==n
    cols[j]=col
    groups[meta,tuple(col)].append(j)
print([g for g in groups.values() if len(g)>1])
print('diff',[(i,sum(x!=y for x,y in zip(cols[i],cols[86]))) for i in (1,85,86,87,88,89,90)])

from collections import Counter
eff=subprocess.check_output([root/'probe','effects'])
print('action digest',hashlib.sha256(eff).hexdigest())
action=defaultdict(list)
for line in eff.splitlines():
    j,i,b,k,*A=line.split()
    assert len(A)==int(k) and int(i)==len(action[int(j)])
    action[int(j)].append((int(b),tuple(A)))
assert all(len(action[j])==n for j in range(m))
for t in [87,88,89,90]:
    print(t,Counter((u==v,i,j) for (i,u),(j,v) in zip(action[86],action[t])))
meta={int(r.split()[0]):r.split()[1] for r in lines}
rel=defaultdict(list)
for j in range(m):
    rel[meta[j],tuple(v for _,v in action[j])].append(j)
print('shape',[g for g in rel.values() if len(g)>1])

base={i:min(g) for g in groups.values() for i in g}
canon={j:(86 if 86<=j<=89 else j) for j in range(95)}
assert all([a for _,a in action[j]]==[a for _,a in action[86]] and meta[j]==meta[86] for j in range(86,90))
def same(q,v,z,fold):
    return z==v or (fold and q<165 and canon[z]==canon[v])
import itertools,sys,subprocess,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from functools import cache
root=Path(sys.argv[5])
assert hashlib.sha256((root/'probe').read_bytes()).hexdigest()=='5a1aaf7ca9994d7177a425c031d0c6394f9c28d7d7fe1859f19ac230298462a6'
table=(root/'table').read_bytes()
assert hashlib.sha256(table).hexdigest()=='0d2b1b95fee23e2bfd412923123c5fbe1cd863ccfb962fd0b73c498dd671f076'
rows=[[tuple(map(int,x.split(b','))) for x in r.split(b';')[:-1]] for r in table.splitlines()]
work=Counter()
def step(q,c):
    assert work['all']<5000000
    work['all']+=1
    work[phase]+=1
    return rows[c][q+(165 if q>=165 else 0)+((129 if q>=165 else 165) if c==0 else 0)]
def walk(s,q,i,log):
    token=i
    mark=-1
    sym=0
    kw=q>=165
    while True:
        ch=s[i] if i<len(s) else 0
        u=step(q,ch)
        log.append((i,q,u))
        nxt,skip,setmark,val,yes=u
        assert setmark==yes and (val!=65535)==yes
        if yes:mark=i;sym=val
        if nxt<0:break
        if ch:
            i+=1
            if skip:token=i
        q=nxt+165*kw
    return token,mark,i,sym,int(mark!=-1),ch if not kw and mark<0 else -1
def compile_guard(scans,blocks,cost,fold):
    birth=defaultdict(list)
    for j,(q,i,t,m,p,z,y,e) in enumerate(scans):
        assert y==(m!=-1)
        birth[i].append((j,q,i==t,m==-1 and z==0))
    def move(active,i,ch):
        cost['positions']+=1
        out=[]
        active=active+tuple(birth.get(i,()))
        cost['span']=max(cost['span'],len(active))
        for j,q,T,M in active:
            _,_,t,m,p,z,_,e=scans[j]
            while True:
                nxt,skip,setmark,val,yes=step(q,ch)
                if setmark:M=i==m and same(q,val,z,fold)
                if nxt<0:
                    if i!=p or not T or not M or (e>=0 and ch!=e):return None
                    break
                q=nxt+165*(q>=165)
                if ch:
                    if i>=p:return None
                    if skip:T=i+1==t
                    out.append((j,q,T,M))
                    break
        return tuple(out)
    nodes=[None,None]
    known={}
    @cache
    def go(b,active):
        cost['states']+=1
        if b==len(blocks):return int(not active)
        i,menu=blocks[b]
        kids=[]
        for word in menu:
            a=active
            for x,ch in enumerate(word,i):
                a=move(a,x,ch)
                if a is None:break
            kids.append(0 if a is None else go(b+1,a))
        if len(set(kids))==1:return kids[0]
        key=b,tuple(kids)
        if key not in known:known[key]=len(nodes);nodes.append(key)
        return known[key]
    root=go(0,())
    cost['nodes']+=len(nodes)-2
    go.cache_clear()
    def check(indices):
        k=root
        while k>1:
            cost['query']+=1
            b,kids=nodes[k]
            k=kids[indices[b]]
        return k
    return nodes,root


def discover(data):
    n=len(data[0])
    variable=[len(set(col))>1 for col in zip(*data,strict=True)]
    ends=[0]+[i for i in range(1,n) if variable[i]!=variable[i-1]]+[n]
    blocks=[]
    words=[[] for _ in data]
    for i,j in zip(ends,ends[1:]):
        options={}
        for w,s in zip(words,data):
            x=s[i:j]
            w.append(options.setdefault(x,len(options)))
        blocks.append((i,list(options)))
    blocks.append((n,[b'\0']))
    for w in words:w.append(0)
    return blocks,words
ops=Counter()
def charge(k):
    assert ops['ticks']<2000000
    ops['ticks']+=1
    ops[k]+=1
class Index:
    def __init__(self,method,blocks):
        self.method=method
        self.nodes=[None]
        self.known={}
        self.arms=[]
        self.root=0
        self.blocks=blocks
        self.edges={}
        self.leaves=[None]
    def node(self,i,v):
        if len(set(v))==1:return v[0]
        key=i,v
        if key not in self.known:
            self.known[key]=len(self.nodes)
            self.nodes.append(key)
            ops['children']+=len(v)
        return self.known[key]
    def merge(self,a,b):
        @cache
        def go(x,y):
            charge('apply')
            if x<0 or y==0:return x
            if x==0:return y
            j,u=self.nodes[x]
            k,v=self.nodes[y] if y>0 else (len(self.blocks),())
            i=min(j,k)
            out=[]
            for t in range(len(self.blocks[i][1])):
                charge('pairs')
                out.append(go(u[t] if i==j else x,v[t] if i==k else y))
            return self.node(i,tuple(out))
        z=go(a,b)
        go.cache_clear()
        return z
    def find(self,w):
        def query(k):
            charge('tests')
            b=-1
            while k>0:
                charge('edges')
                b,v=self.nodes[k]
                k=v[w[b]]
            return k,b
        if self.method=='linear':
            for k in self.arms:
                x,_=query(k)
                if x:return x,None
            return 0,None
        if self.method=='union':
            return query(self.root)[0],None
        key=None
        while key in self.edges:
            k=self.edges[key]
            x,b=query(k)
            if x:return x,None
            key=k,b
        return 0,key
    def insert(self,key,answer,g):
        nodes,root=g
        leaf=-len(self.leaves)
        self.leaves.append(answer)
        mapping=[0,leaf]
        for i,v in nodes[2:]:
            mapping.append(self.node(i,tuple(mapping[j] for j in v)))
        arm=mapping[root]
        assert arm
        if self.method=='linear':self.arms.append(arm)
        elif self.method=='union':self.root=self.merge(self.root,arm)
        else:
            assert key not in self.edges
            self.edges[key]=arm
    def reachable(self):
        seen=set()
        def go(x):
            if x<=0 or x in seen:return
            seen.add(x)
            for y in self.nodes[x][1]:go(y)
        for k in list(self.edges.values())+self.arms+[self.root]:go(k)
        return len(seen)

phase='compiler'
class Monitor:
    def __init__(self,mode,accepted):
        self.mode=mode
        self.cost=Counter()
        self.log=[]
        self.bad=set()
        self.s={}
        bins=defaultdict(list)
        for i,d in enumerate(accepted):
            if d is not None and 0<len(d)<=1024 and min(d)>0 and max(d)<128:
                self.cost.update(reg=len(d))
                bins[len(d),tuple(k for k,c in enumerate(d) if c==10)].append(i)
        for G in bins.values():
            blocks,words=discover([accepted[i] for i in G])
            self.cost.update(blocks=len(blocks),menu=sum(len(v) for _,m in blocks for v in m))
            idx=Index('union',blocks)
            for i,w in zip(G,words,strict=True):
                assert b''.join(m[v] for v,(_,m) in zip(w,blocks,strict=True))==accepted[i]+b'\0'
                self.s[i]=accepted[i],w,idx
        print('discovered',mode,sorted(map(len,bins.values())),self.cost,flush=True)
    def lookup(self,i,data):
        registered,w,idx=self.s[i]
        assert data==registered
        self.cost.update(bound=len(data))
        pre=ops.copy()
        hit,_=idx.find(w)
        self.cost.update(ops-pre)
        return idx.leaves[-hit] if hit else None
    def batch(self,items,t,r):
        pending=[(i,d) for i,d in items if i not in self.bad and self.lookup(i,d) is None]
        if not pending:return
        packets=[f'{len(d)} 1\n'.encode()+d for i,d in pending]
        assert len(self.log)+len(packets)<=380
        blob=subprocess.check_output([root/'probe','force'],input=b''.join(packets))
        self.cost.update(launches=1)
        for (i,d),packet,out in zip(pending,packets,blob.splitlines(keepends=True),strict=True):
            self.consume(i,d,t,r,packet,out)
    def consume(self,i,data,t,r,packet,out):
        force=True
        key=None
        raw,vis,obs,label=out.decode().rstrip('\n').split('\t')
        f=list(map(int,obs.split(',')))
        scans=tuple(tuple(map(int,x.split(','))) for x in raw.split() if x[0].isdigit())
        self.cost.update(parses=1,visits=int(vis),slots=f[3],checked=f[8],hypothetical=f[9],tx=len(packet),rx=len(out))
        ok=not force or f[0]<4096 and not f[6] and not f[7]
        self.log.append(dict(i=i,t=t,r=r,ok=ok,forced=force,row=out.decode()))
        if not ok:
            self.cost.update(denied=1)
            if self.mode=='remember':self.bad.add(i)
            return None,'refuse'
        issue=None
        if label!='clean':
            line,col,msg=label.split(':',2)
            assert msg=='unexpected syntax' or msg.startswith('missing ')
            issue=dict(line=int(line),byte_column=int(col),message=msg)
        self.log[-1]['issue']=issue
        if hasattr(self,'proof'):return issue,i
        _,w,idx=self.s[i]
        existing=self.lookup(i,data)
        if existing:
            assert existing[0]==issue
            self.cost.update(duplicates=1)
            self.log[-1]['duplicate']=existing[1]
            return existing
        start=work['compiler']
        guard=compile_guard(scans,idx.blocks,self.cost,force)
        self.cost.update(compile=work['compiler']-start)
        pre=ops.copy()
        idx.insert(key,(issue,i),guard)
        k,_=idx.find(w)
        assert k and idx.leaves[-k]==(issue,i)
        self.cost.update(ops-pre)
        return issue,i

