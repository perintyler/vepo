from bisect import bisect_left
from collections import Counter
from proof import norm
def enc(x):
    assert 0<=x<2**63
    return bytes([x]) if x<128 else bytes([128+x%128])+enc(x>>7)
def pack(L):return b''.join(map(enc,L))
def zz(x):return x*2 if x>=0 else -1-x*2
def read(b):
    w=0
    for j,x in enumerate(b):
        w+=(x%128)<<(7*j)
        if x<128:return w,b[j+1:]
    raise ValueError('short')
def events(row):
    for x in row.split('\t')[0].split():
        if x[0].isdigit():
            q,p,t,m,r,z,y,e=map(int,x.split(','))
            yield p,(q,t-p,m-p if m>=0 else -1,r-p,z,y,e)
def render(E):
    return ' '.join(','.join(map(str,(q,p,p+a,p+b if b>=0 else -1,p+c,z,y,e))) for p,(q,a,b,c,z,y,e) in E)
class Writer:
    def __init__(self,scope,var,project):
        self.scope,self.var,self.project=scope,var,project
        self.seen=set()
        self.tags={}
        self.seq=0
        self.C=Counter()
    def send(self,i,source,row):
        D={}
        new=[]
        W=[]
        prev=0
        issue=row.rstrip('\n').split('\t')[-1].encode()
        header=row.split('\t')[1:-1]
        counters=pack([int(header[0]),*map(int,header[1].split(','))])
        for p,v in events(row):
            self.C['calls']+=1
            q,*u=v
            if self.project:
                s=source[p:p+1+u[2]]
                self.C['slice']+=len(s)
                key=q,s
                n=bisect_left(self.var,p)
                h=q,p,norm(q,u)
                active=n<len(self.var) and self.var[n]<=p+u[2]
                keep=(active and h not in D) or key not in self.seen
                self.seen.add(key)
                D[h]=True
                if not keep:continue
                self.C['var' if active else 'extra']+=1
            if v not in self.tags:
                self.tags[v]=len(self.tags)
                new.extend(zz(x) for x in v)
            W.extend([zz(p-prev),self.tags[v]])
            prev=p
        self.C['fields']+=len(W)+len(new)
        pkt=self.scope+pack([self.seq,i,len(issue)])+issue+enc(len(counters))+counters+pack([len(new)//7,*new,len(W)//2,*W])
        self.seq+=1
        return enc(len(pkt))+pkt
class Reader:
    def __init__(self,scope):
        self.scope=scope
        self.seq=0
        self.tags=[]
    def get(self,i,b):
        size,b=read(b)
        if size!=len(b) or not b.startswith(self.scope):raise ValueError('scope/frame')
        b=b[len(self.scope):]
        def nat():
            nonlocal b
            w=0
            for j,x in enumerate(b):
                w+=(x%128)<<(7*j)
                if x<128:
                    b=b[j+1:]
                    return w
            raise ValueError('short')
        def signed():
            x=nat()
            return x//2 if x%2==0 else -1-x//2
        def blob():
            nonlocal b
            n=nat()
            v,b=b[:n],b[n:]
            return v
        if nat()!=self.seq or nat()!=i:raise ValueError('order')
        issue=blob().decode()
        c=blob()
        counts=[]
        while c:
            k,c=read(c)
            counts.append(k)
        tags=self.tags+[tuple(signed() for _ in range(7)) for _ in range(nat())]
        p=0
        W=[]
        for _ in range(nat()):
            p+=signed()
            W.append((p,tags[nat()]))
        if b:raise ValueError('tail')
        self.seq+=1
        self.tags=tags
        return W,issue,counts
