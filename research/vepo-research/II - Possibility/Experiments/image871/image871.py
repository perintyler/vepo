from inputs871 import *
from collections import Counter

class Diagram:
    def __init__(self,bits,ext,W,cap,w):
        if len(bits)+len(ext)>256 or cap>64:raise OverflowError('width')
        self.w=w
        self.ids=bits+ext
        self.pos={i:j for j,i in enumerate(self.ids)}
        self.cost=[W[i] for i in bits]+[cap+1]*len(ext)
        self.n=len(self.ids)
        self.nodes=[(self.n,0,0),(self.n,1,1)]
        self.pool={}
        self.memo={}
        self.counter=Counter()
    def node(self,i,a,b):
        if a==b:return a
        assert self.nodes[a][0]>i and self.nodes[b][0]>i
        key=i,a,b
        if key not in self.pool:
            self.w.charge('live',1)
            if len(self.nodes)>=160000:raise OverflowError('nodes')
            self.pool[key]=len(self.nodes)
            self.nodes.append(key)
        return self.pool[key]
    def save(self,key,z):
        if len(self.memo)>=500000:raise OverflowError('memo')
        self.counter[key[0]]+=1
        self.memo[key]=z
        return z
    def apply(self,op,x,y):
        self.w.charge('apply',1)
        if op!='diff' and x>y:x,y=y,x
        if op=='and':
            if not x or x==y:return x
            if x==1:return y
        if op=='or':
            if not x:return y
            if x==1 or x==y:return x
        if op=='diff':
            if x==y or not x or y==1:return 0
            if not y:return x
        key=op,x,y
        if key not in self.memo:
            i,a,b=self.nodes[x];j,c,d=self.nodes[y]
            if i>j:a=b=x
            if j>i:c=d=y
            self.save(key,self.node(min(i,j),self.apply(op,a,c),self.apply(op,b,d)))
        return self.memo[key]
    def up(self,x,k):
        self.w.charge('shift',1)
        if x<2 or k==0:return x
        key='up',x,k
        if key not in self.memo:
            i,a,b=self.nodes[x]
            l=self.up(a,k)
            h=self.up(b,k)
            if k>=self.cost[i]:
                h=self.apply('or',h,self.up(a,k-self.cost[i]))
            self.save(key,self.node(i,l,h))
        return self.memo[key]
    def cube(self,values):
        self.w.charge('cube',len(values))
        root=1
        for i,bit in sorted(values.items(),reverse=True):
            root=self.node(i,0,root) if bit else self.node(i,root,0)
        return root
    def match(self,root,values):
        while root>=2:
            self.w.charge('lookup',1)
            i,a,b=self.nodes[root]
            root=b if self.ids[i] in values else a
        return bool(root)
    def path(self,root):
        vals={}
        assert root
        while root>=2:
            i,a,b=self.nodes[root]
            vals[i]=a==0
            root=a or b
        return vals
    def count(self,root):
        table={0:0,1:1}
        def total(i,start):
            j,a,b=self.nodes[i]
            if i not in table:
                self.w.charge('total',1)
                table[i]=total(a,j+1)+total(b,j+1)
            return table[i]<<(j-start)
        return total(root,0)
    def exclusions(self,good,static):
        bad=self.apply('diff',static,good)
        while bad:
            values=self.path(bad)
            for j in list(values):
                v=values.pop(j)
                if self.apply('and',self.cube(values),good):values[j]=v
            clause=tuple(-self.ids[j] if v else self.ids[j] for j,v in sorted(values.items()))
            self.w.charge('exclusion',len(clause)+1,2000000)
            bad=self.apply('diff',bad,self.cube(values))
            yield clause
    def check(self,clauses,static,expected):
        z=static
        for c in clauses:
            z=self.apply('diff',z,self.cube({self.pos[abs(t)]:t<0 for t in c}))
        assert z==expected

def build(bits,local,W,cap,w):
    ext=scope(local)
    dd=Diagram(bits,ext,W,cap,w)
    static=1
    for n,p,t in local:
        z={dd.pos[i]:i in n for i in n|p|t}
        static=dd.apply('diff',static,dd.cube(z))
    first=dd.cube({i:False for i in range(len(bits))})
    assert dd.apply('and',first,static)==first
    seq=[first]
    for _ in range(len(bits)+1):
        y=dd.apply('and',dd.up(seq[-1],cap),static)
        if y==seq[-1]:break
        seq.append(y)
    else:assert False
    return dd,seq,static

def compare(bits,local,W,cap,dd,seq,w):
    ext=scope(local)
    if len(bits)>12 or len(bits)+len(ext)>16:return False
    w.charge('subsets',1<<(len(bits)+len(ext)),2000000)
    for e in range(1<<len(ext)):
        T={v for j,v in enumerate(ext) if e>>j&1}
        table,_,_=reachable(bits,local,T,W,cap,w)
        for m in range(1<<len(bits)):
            values=T|{v for j,v in enumerate(bits) if m>>j&1}
            assert dd.match(seq[-1],values)==(m in table)
    return True

def compile_rows(G,rules,W,cap,w,checks=None):
    extra=set()
    for block in components(W,rules,w):
        if sum(W[i] for i in block)<=cap:continue
        bits=sorted(block)
        for sign,local in zip([1,-1],contexts(block,rules,w)):
            info=dict(bits=bits,sign=sign,ext=scope(local))
            if checks is not None:checks.append(info)
            dd,seq,static=build(bits,local,W,cap,w)
            info.update(raw=1<<dd.n,valid=dd.count(static),reachable=dd.count(seq[-1]),steps=len(seq)-1,
                        core=len(dd.nodes),visits=dict(dd.counter))
            clauses=list(dd.exclusions(seq[-1],static))
            dd.check(clauses,static,seq[-1])
            info.update(total=len(dd.nodes),memo=len(dd.memo),cuts=len(clauses))
            if checks is not None:
                info.update(oracle=compare(bits,local,W,cap,dd,seq,w))
            extra.update(tuple(sign*t for t in c) for c in clauses)
    return extra

def translate(G,C,cuts):
    def lit(t):
        i=G[abs(t)][0]
        return i if (t>0)==C[i] else -i
    return {tuple(map(lit,c)) for c in cuts}

if __name__=='__main__':
    for row,A,C,H,K,cap,G,rules,W,pins,w in inputs():
        r=dict(key=row['key'],work=w,checks=[],cap=cap)
        try:
            cuts=translate(G,C,compile_rows(G,rules,W,cap,w,r['checks']))
            rows=H|pins|cuts
            r.update(cuts=sorted(cuts),ends=[valid(x,rows) for x in [A,C]])
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
