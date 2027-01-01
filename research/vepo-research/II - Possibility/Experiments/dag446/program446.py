from local445 import *
SELECT={4,6,8,10,11,12,13,15,16,22,24,25,27,36,46,47,53,54,55,58,67}
def train(H,pair):
    i=H.index(pair)
    z=[Fraction(0),*knots(H),Fraction(1)]
    q=(z[i]+z[i+1])/2
    v=q.numerator
    return q.denominator-v,v
def designs(ts,x,L):
    data=list(budgets(ts,x,L))
    X,Y=map(list,zip(*[(a,b) for (rows,a,b),m in data]))
    parts=segments(x,data)
    assert min(verify(parts,X,Y,SELECT,L))>=0
    choose={}
    for n,H,i,j in parts:
        if n not in SELECT:
            a,b=min(X[i:j]),min(Y[i:j])
            choose[n,i]=min(H,key=lambda p:(max(p[0]*(b+1),p[1]*(a+1)),sum(p)))
    current={n:t.old for n,t in ts.items()}
    for k,s in enumerate([None]+x):
        for n in ([len(s)] if s else ts):
            t=ts[n]
            if s:current[n]^=t.bits[s]
            d=current[n]
            H=t.value(d)
            if (n,k) in choose:
                a,b=choose[n,k]
                p=a+H[0][0],b+H[-1][1]
                opts=[p,p]
            elif n in SELECT:opts=[H[0],H[-1]]
            else:
                assert len(H)==1
                opts=[H[0]]*2
            yield k,n,d,[(p,train(H,p)) for p in opts]
class DAG:
    def __init__(self):
        self.nodes=[None,None]
        self.index={}
        self.L=Work()
    def add(self,i,children):
        self.L.charge("expanded",1)
        key=i,tuple(children)
        val=self.index.get(key)
        if val is None:
            self.L.charge("nodes",1,500000)
            self.L.charge("edges",len(children),2000000)
            val=len(self.nodes)
            self.index[key]=val
            self.nodes.append(key)
        return val
    def test(self,root,s):
        q=root
        probes=0
        while q>1:
            i,edges=self.nodes[q]
            probes+=1
            q=next((child for byte,child in edges if byte==s[i]),0)
        return q,probes
    def prove(self,root,n,expected):
        seen=set()
        word=bytearray(n)
        def visit(q,used):
            if not q:return
            if q==1:
                assert used==(1<<n)-1 and bytes(word) not in seen
                seen.add(bytes(word))
                return
            self.L.charge("proof",1)
            i,edges=self.nodes[q]
            assert 0<=i<n and not used>>i&1
            assert len(set(b for b,c in edges))==len(edges)
            for b,c in edges:
                assert 0<c<q
                word[i]=b
                visit(c,used|1<<i)
        visit(root,0)
        assert seen==expected
def prepare(t):
    t.words=sorted(t.bits)
    t.bytecols=[[(t.words[(b&-b).bit_length()-1][i],b) for b in col] for i,col in enumerate(t.cols)]
    t.queries=0
    for plane in t.planes:
        for z in plane:t.queries|=z
    t.weights=[(t.bits[s],s,t.weight(t.bits[s])) for s in t.words if t.bits[s]&t.queries]
def build(t,dag,d,u,v,trie=False):
    if not d:return 0
    def child_position(keys,rows,free):
        if not rows or trie:return (free&-free).bit_length()-1
        want=evaluate(t.memo[keys,rows],u,v)
        p,q=t.weight(rows)
        for pos in bits(free):
            i=pos.bit_length()-1
            total=p*u+q*v
            for g in t.cols[i]:
                if g&keys and g&rows:
                    H=t.memo.get((g&keys,g&rows))
                    if not H or (g&keys==keys and g&rows==rows):break
                    total+=evaluate(H,u,v)
            else:
                if total==want:return i
        raise AssertionError("missing continuation")
    def rec(keys,rows,free,i=None):
        if not free:return 1
        if i is None:i=child_position(keys,rows,free)
        rest=free^(1<<i)
        if not (keys&(keys-1)):
            s=t.words[keys.bit_length()-1]
            return dag.add(i,[(s[i],rec(keys,rows if not rows or trie else rows&next(g for g in t.cols[i] if g&keys),rest))])
        parts=[(b,rec(keys&g,rows&g,rest)) for b,g in t.bytecols[i] if keys&g]
        return dag.add(i,parts)
    j=0 if trie else min(range(t.n),key=lambda i:sum(evaluate(tab[m&d],u,v) for m,tab in t.roots[i]))
    return rec(d,t.queries&~d,(1<<t.n)-1,j)
def check(t,d,dag,root):
    dag.prove(root,t.n,{s for s,b in t.bits.items() if b&d})
    a=b=0
    for mask,s,(p,q) in t.weights:
        hit,c=dag.test(root,s)
        assert hit==bool(mask&d)
        dag.L.charge("probes",c)
        a+=c*p
        b+=c*q
    return a,b
