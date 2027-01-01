from full718 import *

def pack(ids):
    return sum(1<<i for i in ids)

class Circuit:
    def __init__(self,args,policy=1):
        self.args=args
        self.policy=policy
        self.w=Work()
        self.memo={}
        self.nodes=[None,("leaf",0,0)]
        self.dom=[0,0]
        self.low=[float('inf'),0]
        self.rows,self.cost,self.flags=exact(args,self.w)
    def make(self,op,fields,domain):
        self.w.charge("nodes",1,80000)
        self.w.charge("arcs",len(fields),2000000)
        self.w.charge("bits",domain.bit_length())
        self.nodes.append((op,*fields))
        self.dom.append(domain)
        self.low.append(fields[1] if op=='leaf' else (min if op=='or' else sum)(self.low[n] for n in fields))
        return len(self.nodes)-1
    def leaf(self,fixed):
        mask=pack(self.flags[i] for i in fixed if i in self.flags)
        fee=len(self.cost&fixed)
        return self.make('leaf',(mask,fee),mask) if mask or fee else 1
    def product(self,children):
        out=[]
        dom=0
        for n in children:
            if not n:return 0
            if n!=1:
                assert not dom&self.dom[n]
                dom|=self.dom[n]
                out.append(n)
        if len(out)<2:return out[0] if out else 1
        return self.make('prod',out,dom)
    def assign(self,rows,pins,depth):
        s=restrict(rows,pins,self.w)
        if s is None:return 0
        fixed,tail=s
        child=self.visit(tail,depth+1)
        return self.product((child,self.leaf(fixed))) if child else 0
    def compile(self):
        rows=self.rows
        self.root=0 if frozenset() in rows else self.assign(rows,{t for r in rows if len(r)==1 for t in r},0)
    def pivot(self,rows,freq,visible):
        if self.policy==0:return min(visible,key=lambda i:(-freq[i],i))
        values={}
        for row in rows:
            for t in row:
                if abs(t) in visible:
                    self.w.charge("score",len(row))
                    values[abs(t)]=max(values.get(abs(t),0),max(freq[abs(j)] for j in row))
        return min(visible,key=lambda i:(-values[i],-freq[i],i))
    def visit(self,rows,depth):
        if depth>400:raise OverflowError("depth")
        if not rows:return 1
        if rows in self.memo:return self.memo[rows]
        self.w.charge('states',1,150000)
        self.w.charge('cells',sum(map(len,rows)),2000000)
        parts=list(components(rows,self.w))
        if len(parts)>1:r=self.product(self.visit(p,depth+1) for p in parts)
        else:
            freq=Counter(abs(t) for row in rows for t in row)
            visible=self.flags.keys() & freq.keys()
            if visible:
                i=self.pivot(rows,freq,visible)
                a=self.assign(rows,{-i},depth)
                b=self.assign(rows,{i},depth)
                assert not self.dom[a]>>self.flags[i]&1 and (not b or self.dom[b]>>self.flags[i]&1)
                r=self.make("or",(a,b),self.dom[a]|self.dom[b]) if a and b else a or b
            elif all(min(row)<0 for row in rows):r=1
            else:
                i=min(freq,key=lambda i:(-freq[i],i))
                r=min((self.assign(rows,{t},depth) for t in (-i,i)),key=self.low.__getitem__)
        self.memo[rows]=r
        return r
    def query(self,yes=set(),no=set()):
        y,n=pack(yes),pack(no)
        if y&n or y&~self.dom[self.root]:return None
        temp=[None]
        for j,(op,*fields) in enumerate(self.nodes[1:],1):
            self.w.charge("query",len(fields))
            if op=='leaf':
                m,f=fields
                a=None if m&n else (1,f,f,1)
            elif op=='prod':
                a=(1,0,0,1)
                for k in fields:
                    b=temp[k]
                    if not b:
                        a=None
                        break
                    u,s,v,w=a
                    t,h,r,x=b
                    a=(u*t,s*t+h*u,v+r,w*x)
            else:
                a=None
                for k in fields:
                    b=temp[k]
                    if not b or y&self.dom[j]&~self.dom[k]:continue
                    if not a:a=b
                    else:
                        u,s,v,w=a
                        t,h,r,x=b
                        a=(u+t,s+h,min(v,r),w*(v<=r)+x*(v>=r))
            temp.append(a)
        return temp[self.root]
