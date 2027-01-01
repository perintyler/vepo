import sys,subprocess,hashlib
from pathlib import Path
from collections import defaultdict
root=Path(sys.argv[1])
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
canon={i:min(g) for g in groups.values() for i in g}
assert canon[0]==0 and canon[1]==1 and list(canon.values()).count(1)==1
assert list(canon.values()).count(0)==1
assert canon[86]==canon[87]==86
canon={i:86 if i==87 else i for i in range(95)}
def same(q,v,z,fold):
    return z==v or (fold and q<165 and canon[z]==canon[v])
import itertools,sys,subprocess,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from functools import cache
root=Path(sys.argv[1])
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
    return nodes,root
def oracle(samples):
    result=[]
    for i in range(0,len(samples),225):
        a=samples[i:i+225]
        stream=b''.join(str(len(s)).encode()+b'\n'+s for s in a)
        result+=subprocess.check_output([root.parent/'serial54'],input=stream).decode().splitlines()
    return [r.split('\t')[-1] for r in result]

import random,gzip,json,math
def fixtures():
    with gzip.open(Path(__file__).parent.parent/'saved192/payload2.json.gz') as f:
        d=json.load(f)
    seq=[]
    for _,_,ops,_ in d['saved']:
        v,=json.loads(ops)
        x=v['op']
        if x['kind']!='replace_anchor':continue
        assert x['anchor_before']+x['target']+x['anchor_after']==d['source']
        seq.append((x['anchor_before']+x['replacement']+x['anchor_after']).encode())
    r=random.Random(193)
    r.shuffle(seq)
    yield 'saved',seq
    def cube(n,menu,tail):
        return [b'package p\n'+b''.join(b'var x = '+x+b'\n' for x in w)+tail for w in itertools.product(menu,repeat=n)]
    miss=cube(8,[b'123',b'10i'],b'')
    yield 'miss',miss
    r.shuffle(miss)
    yield 'random',miss
    yield 'octal',cube(4,[b'07',b'08',b'17',b'18'],b'')
    yield 'split',cube(4,[b'123',b'1.2',b'10i'],b'func f( {\n')
    yield 'wide',[b'package p\nvar x = '+b' '.join([s]*40)+b'\n' for s in (b'1234',b'1.23',b'0xFF',b'0o77',b'0b01',b'1e+1')]
    yield 'damage',[b'package p\nvar x = '+b' '.join(t)+b'\n' for t in itertools.product((b')',b'1',b'X',b'+'),repeat=3)]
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

for n in (2,4,8,12,16):
    bits=(n-1).bit_length()
    for reverse in (False,True):
        # Variables x[0:n] then suffix selector, or selector then x.
        idx=Index('union',[(k,[0,1]) for k in range(n+bits)])
        for j in range(n):
            select=[(k+int(not reverse)*n,int(bit)) for k,bit in enumerate(f'{j:0{bits}b}')]
            fixed=sorted(select+[(j+bits*reverse,1)])
            arm=-1-j
            for b,v in reversed(fixed):
                arm=idx.node(b,(0,arm) if v else (arm,0))
            idx.root=idx.merge(idx.root,arm)
        print(n,reverse,'reachable',idx.reachable(),'allocated',len(idx.nodes)-1,ops['ticks'],flush=True)
        if n<=8:
            for w in itertools.product(range(2),repeat=n+bits):
                x,s=(w[bits:],w[:bits]) if reverse else (w[:n],w[n:])
                q=int(''.join(map(str,s)),2)
                assert idx.find(w)[0]==(-q-1 if q<n and x[q] else 0)
        if not reverse:assert idx.reachable()>=2**n-1
# A first-failure split where the second equivalence class is fragmented.
for method in ['linear','route','union']:
    idx=Index(method,[(0,[0,1]),(1,[0,1])])
    for w in [(0,0),(0,1),(1,1),(1,0)]:
        got,key=idx.find(w)
        val=0 if w==(0,0) else 1
        if not got:
            guard=([None,None,(1,(1,0)),(0,(2,0))],3) if not val else ([None,None,(1,(0,1)),(0,(2,1))],3)
            idx.insert(key,val,guard)
        else:assert idx.leaves[-got]==val
    print(method,len(idx.leaves)-1)
print(ops)

