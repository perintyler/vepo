from collections import deque,Counter
from pathlib import Path
import math,sys,json
from products import bits
base=Path(__file__).resolve().parent.parent

class Manager:
    def __init__(self,n):
        self.n=n
        self.node=[(n+1,0,0),(n+1,1,1)]
        self.unique={}
        self.apply={}
        self.memo={}
        self.visits=0
    def mk(self,i,l,h):
        if l==h:return l
        k=i,l,h
        if k not in self.unique:
            if len(self.node)>=150000:raise OverflowError('bdd')
            self.unique[k]=len(self.node)
            self.node.append(k)
        return self.unique[k]
    def op(self,a,b,is_or):
        if a>b:a,b=b,a
        if a==b:return a
        if a<=1:return a if bool(a)==is_or else b
        k=a,b,is_or
        if k not in self.apply:
            i,x,y=self.node[a]
            j,s,t=self.node[b]
            if i<j:s=t=b
            if i>j:x=y=a
            v=self.mk(min(i,j),self.op(x,s,is_or),self.op(y,t,is_or))
            if len(self.apply)>=400000:raise OverflowError('apply')
            self.apply[k]=v
        return self.apply[k]
    def reach(self,r,graph,masks):
        g=[0]*len(graph)
        g[r]=1
        urgent=deque([r])
        queue=deque()
        done=[0]*len(g)
        while urgent or queue:
            u=(urgent or queue).popleft()
            if done[u]==g[u]:continue
            a=done[u]=g[u]
            for v,x in graph[u]:
                self.visits+=1
                if self.visits>250000:raise OverflowError('edges')
                if g[v]==1:continue
                y=a if not x else self.op(a,self.mk(abs(x),int(x<0),int(x>0)),False)
                z=self.op(g[v],y,True)
                if z!=g[v]:
                    g[v]=z
                    (urgent if z==1 else queue).append(v)
        out=[0]*self.n
        for mask,val in zip(masks,g,strict=True):
            for b in bits(mask):
                i=b.bit_length()-1
                out[i]=self.op(out[i],val,True)
        return out
    def count(self,terms):
        # exact expectation times 2^n, including variables skipped by reduction
        fixed=sum(v==1 for v in terms)
        k=tuple(sorted(v for v in terms if v>1))
        if not k:return 1<<(fixed+self.n)
        if k not in self.memo:
            i=min(self.node[v][0] for v in k)
            result=sum(self.count([self.node[v][t] if self.node[v][0]==i else v for v in k]) for t in [1,2])
            assert result%2==0
            if len(self.memo)>=75000:raise OverflowError('moments')
            self.memo[k]=result//2
        return self.memo[k]<<fixed
    def value(self,x,terms):
        mask=0
        for j,u in enumerate(terms):
            while u>1:
                i,l,h=self.node[u]
                u=h if x>>(i-1)&1 else l
            mask|=u<<j
        return mask
    def stats(self):return [len(self.node),len(self.apply),self.visits,len(self.memo)]

def direct(x,r,g,m):
    reached={r}
    q=[r]
    mask=0
    while q:
        u=q.pop()
        mask|=m[u]
        for v,t in g[u]:
            if v not in reached and (not t or bool(x>>(abs(t)-1)&1)==(t>0)):
                reached.add(v)
                q.append(v)
    return mask

def inputs(folder,tag):
    data=json.loads((base/f'whole87/{tag}B.json').read_bytes())
    graph=json.loads((folder/(tag+'.json')).read_bytes())
    _,rows,var=data
    return graph,sorted(rows),len(var)

def main(folder):
    for tag in ['021','604','513','615','402']:
        g,rows,n=inputs(folder,tag)
        m=[r[1] for r in rows]
        def key(i,x,y):
            return (rows[i][x].bit_count(),rows[i][y].bit_count(),rows[i][0])
        roots=list(dict.fromkeys(max(range(len(rows)),key=lambda i:key(i,x,y)) for x,y in [(3,2),(2,3)]))
        for r in roots:
            name,_,lo,hi=rows[r]
            print(tag,r,name,lo.bit_count(),hi.bit_count(),flush=True)
            d=Manager(n)
            try:
                f=d.reach(r,g,m)
                always=sum(1<<i for i,v in enumerate(f) if v==1)
                ever=sum(1<<i for i,v in enumerate(f) if v)
                assert not lo&~always and not ever&~hi
                for x in [0,(1<<n)-1]:
                    assert direct(x,r,g,m)==d.value(x,f)
                print('dynamic',always.bit_count(),ever.bit_count(),len(set(f)),flush=True)
                a,b=divmod(d.count(f),1<<n)
                assert b==0 and (1<<always.bit_count())<=a<=1<<ever.bit_count()
                print('traces',a,round(math.log2(a),6))
            except OverflowError as exc:print('abstain',exc)
            print('work',*d.stats(),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
