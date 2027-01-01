import sys,subprocess,hashlib
from pathlib import Path
from collections import defaultdict
root=Path(sys.argv[5])
assert hashlib.sha256((root/'probe').read_bytes()).hexdigest()=='8e8a616526fc96252ef76f2cdcf0f284df27590e4aeb015ecf361e0687b5a7cf'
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
root=Path(sys.argv[5])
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
    return check


phase='compile'
from itertools import product
def panels():
    for name,k,choice,tail in [('fault',5,[b'1234',b'1.23'],b'func bad( {\n'),('repair',4,[b'1234',b'1.23'],b''),('negative',3,[b'123',b'10i'],b''),('radix',3,[b'1234',b'0xFF'],b'func bad( {\n')]:
        blocks=[]
        n=0
        for m in [[b'package p\n']]+[v for i in range(k) for v in ([b'var A%d = '%i],choice,[b'\n'])]+[[tail],[b'\0']]:
            blocks.append((n,m))
            n+=len(m[0])
        for w in product(*(range(len(m)) for _,m in blocks)):
            yield name,blocks,w,b''.join(m[j] for j,(_,m) in zip(w,blocks))[:-1]
panel=list(panels())
class Monitor:
    def __init__(self,allow):
        self.allow=allow
        self.cost=Counter()
        self.guards=defaultdict(list)
        self.log=[]
    def project(self,i,data):
        name,blocks,w,original=panel[i]
        assert data==original
        self.cost.update(bound=len(data))
        for j,test,issue in self.guards[name]:
            self.cost.update(tests=1)
            if test(w):
                self.cost.update(hits=1)
                return issue,j
        assert len(self.log)<150 and len(data)<=1024
        packet=f'{len(data)} 1\n'.encode()+data
        out=subprocess.check_output([root/'probe'],input=packet)
        raw,vis,obs,answer=out.decode().rstrip('\n').split('\t')
        flags,accept,dec,slots,eq,cmp,pairs,refused,push=map(int,obs.split(','))
        scans=tuple(tuple(map(int,x.split(','))) for x in raw.split())
        allow=self.allow and flags<4096 and not refused
        start=work['compile']
        test=compile_guard(scans,blocks,self.cost,allow)
        assert test(w)
        self.cost.update(parses=1,visits=int(vis),tape=len(scans),slots=slots,tx=len(packet),rx=len(out),compile=work['compile']-start)
        issue=None
        if answer!='clean':
            line,col,msg=answer.split(':',2)
            assert msg=='unexpected syntax' or msg.startswith('missing ')
            issue=dict(line=int(line),byte_column=int(col),message=msg)
        self.guards[name].append((i,test,issue))
        self.log.append(dict(i=i,allow=allow,row=out.decode(),issue=issue))
        return issue,i

