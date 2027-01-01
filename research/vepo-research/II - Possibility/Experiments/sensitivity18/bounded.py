from bucket import *
from circuit import Circuit
class Manager:
    def __init__(self,sequence):
        self.level={v:i for i,v in enumerate(sequence)}
        self.table={}
        self.nodes=[(len(sequence),0,0,0)]
        self.bounds=[(0,0)]
        self.memo={}
        self.calls=0
    def node(self,k,lo,hi):
        if lo==hi: return lo
        a,i=lo
        b,j=hi
        ref=(k,i,j,b-a)
        if ref not in self.table:
            if len(self.nodes)>=100000: raise Stop('nodes')
            self.table[ref]=len(self.nodes)
            self.nodes.append(ref)
            self.bounds.append((min(self.bounds[i][0],self.bounds[j][0]+b-a),
                                max(self.bounds[i][1],self.bounds[j][1]+b-a)))
        return a,self.table[ref]
    def expand(self,k,node):
        slot,i,j,d=self.nodes[node]
        return ((0,i),(d,j)) if slot==k else ((0,node),(0,node))
    def apply(self,op,A,B):
        if self.calls>=2000000: raise Stop('operations')
        self.calls+=1
        a,i=A
        b,j=B
        if op=='+':
            if not i or not j: return a+b,i or j
            pre=a+b
            delta=0
        elif op=='-':
            if i==j: return a-b,0
            if j==0: return a-b,i
            pre=a-b
            delta=0
        else:
            if i==j: return max(a,b),i
            if a+self.bounds[i][0]>=b+self.bounds[j][1]: return A
            if b+self.bounds[j][0]>=a+self.bounds[i][1]: return B
            pre=a
            delta=b-a
        key=(op,i,j,delta)
        if key not in self.memo:
            
            k=min(self.nodes[i][0],self.nodes[j][0])
            left,right=self.expand(k,i)
            (x,l),(y,r)=self.expand(k,j)
            lo=self.apply(op,left,(x+delta,l))
            hi=self.apply(op,right,(y+delta,r))
            if len(self.memo)>=100000: self.memo.clear()
            self.memo[key]=self.node(k,lo,hi)
        x,id=self.memo[key]
        return pre+x,id
    def compile(self,n,formula,allvars):
        c=Circuit()
        root=c.compile(formula)
        root=c.product([root]+[c.both(i) for i in sorted(allvars-support(formula))])
        value={1:(0,0)}
        for k,(op,i,j) in enumerate(c.nodes[2:],2):
            if op=='lit':
                value[k]=self.node(self.level[i],(-2*n-2,0),(2*n,0)) if i>0 else (0,0)
            else:
                value[k]=self.apply('+' if op=='*' else 'max',value[i],value[j])
        return value[root]
    def histogram(self,n,root):
        shift,node=root
        depth=len(self.level)
        top=self.nodes[node][0]
        masses={node:Counter({shift:1<<(n-depth+top)})}
        stored=1
        for u in range(node,0,-1):
            if u not in masses: continue
            rank,a,b,d=self.nodes[u]
            weights=masses.pop(u)
            for v,f in ((a,0),(b,d)):
                dist=masses.setdefault(v,Counter())
                gap=self.nodes[v][0]-rank-1
                for x,c in weights.items():
                    if x+f not in dist:
                        stored+=1
                        if stored>=1000000: raise Stop('mass')
                    dist[x+f]+=c<<gap
        return masses[0]

def evaluate(n,r,e,mode,verbose=True):
    c=affected(r,e)
    choices=set(x for g in c for x in g)
    r=tuple(sorted(set(r)&choices))
    f=tuple(sorted(choices))
    seq=[x for x,_ in order(f,mode.replace('reverse',''))]
    if mode.startswith('reverse'): seq.reverse()
    m=Manager(seq)
    def info(): return len(m.nodes),len(m.memo),m.calls
    arm='lexical'
    try:
        a=m.compile(n,r,set(seq))
        first=info()
        arm='strict'
        b=m.compile(n,f,set(seq))
        second=info()
        arm='difference'
        delta=m.apply('-',a,b)
        result=m.histogram(n,delta)
        assert sum(result.values())==(1<<n)
        if verbose: print(mode,'ok',first,second,info(),'range',m.bounds[delta[1]],flush=True)
        return result
    except Stop as ex:
        if verbose: print(mode,'capped',arm,ex,info(),flush=True)
        else: raise

if __name__=='__main__':
    n,r,e=source(sys.argv[1])
    result=None
    for mode in ('fill','reversefill','file'):
        hist=evaluate(n,r,e,mode)
        if hist:
            if result is None: summary(hist,n)
            else: assert result==hist
            result=hist
