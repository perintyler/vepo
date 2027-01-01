from factored_spectrum import *
from face815 import *
class Direct:
    """Distance counts over distinct visible edits, without order-dependent ranks."""

    def __init__(self, model, base, final, callers, chunks, delay=2):
        require(type(delay) is int and 0 <= delay <= 16000)
        self.work = Budget()
        self.arithmetic = Budget()
        self.size = len(chunks)
        self.counts = {}
        rows, payments, flags = formula(model, base, final, callers, chunks, self.work)
        try:
            simple, visible, fixed, expand = reduce_formula(rows, set(flags), self.work)
            if len(visible) > 8192:
                raise OverflowError("visible mask")
            self.names = sorted(visible)
            self.on = {j for i, j in flags.items() if i in fixed}
            self.signs = {j: expand[i] for i, j in flags.items() if i in expand}
            cost = Counter(expand[i] for i in payments if i in expand)
            seq = elimination_order(simple, visible, expand, self.work, delay)
            recipe = Recipe(self.work)
            root = Histograms(seq, recipe, self.work).compile(seq, simple, visible, cost, len(payments & fixed))
        except Infeasible:
            return
        self.raw=recipe,root

def family(z,w):
    recipe,root=z.raw
    names={v:1<<j for j,v in enumerate(z.names)}
    votes=Counter(z.signs.values())
    dag=[None]
    size=[1]
    support=[0]
    pool={}
    done={0:(0,0)}
    for p in recipe.reachable(root):
        op,x,y,base=recipe.proofs[p]
        s,a=done[x.proof]
        w.charge("live",1,200000)
        if op=='lit':
            val=s-votes[y]
            key=op,a,y
            n=size[a]
            bit=names[abs(y)]
            assert support[a]&bit==0
            scope=support[a]|bit
        else:
            t,b=done[y.proof]
            key=op,a,b
            if op=='add':
                assert support[a]==support[b]
                s+=x.shift-base
                t+=y.shift-base
                if s!=t:
                    done[p]=(s,a) if s>t else (t,b)
                    continue
                val=s
                n=size[a]+size[b]
                scope=support[a]
            else:
                assert op=='mul' and base==x.shift+y.shift and not support[a]&support[b]
                val=s+t
                n=size[a]*size[b]
                scope=support[a]|support[b]
        if key not in pool:
            w.charge('dag',1,200000)
            pool[key]=len(dag)
            dag.append(key)
            size.append(bounded(n))
            support.append(scope)
        done[p]=val,pool[key]
    score,top=done[root.proof]
    assert support[top]==(1<<len(z.names))-1
    return score+root.shift-len(z.on),top,dag,size,support

def key(i,j):
    return (i,j) if i<=j else (j,i)

def edges(pair,dag,scope):
    i,j=pair
    if i==j==0:return 'unit',()
    assert i and scope[i]==scope[j]
    a,x,y=dag[i]
    b,u,v=dag[j]
    if a=='add':return 'sum',(key(x,j),key(y,j))
    if b=='add':return 'sum',(key(i,u),key(i,v))
    assert a==b
    if a=='mul':
        assert scope[x]==scope[u] and scope[y]==scope[v]
        return 'prod',(key(x,u),key(y,v))
    assert abs(y)==abs(v)
    return ('same' if y==v else abs(y)),(key(x,u),)
def solve(z,w):
    score,top,dag,size,scope=family(z,w)
    root=top,top
    live=set()
    todo=[root]
    while todo:
        p=todo.pop()
        if p in live:continue
        w.charge("memo",1,500000)
        live.add(p)
        op,children=edges(p,dag,scope)
        w.charge("links",len(children),2000000)
        todo.extend(children)
    order=sorted(live)
    del live
    eq={}
    for p in order:
        op,children=edges(p,dag,scope)
        assert all(q<p for q in children)
        if op=='sum':a=sum(eq[q] for q in children)
        elif op=='prod':a=eq[children[0]]*eq[children[1]]
        elif op=='same':a=eq[children[0]]
        else:a=int(op=='unit')
        if p[0]==p[1]:assert a==size[p[0]]
        eq[p]=bounded(a)
    total=eq[root]
    outside=Counter({root:1})
    pairs=Counter()
    def push(p,n):
        if n:
            w.charge("push",1)
            outside[p]=bounded(outside[p]+n)
    for p in reversed(order):
        n=outside.pop(p,0)
        if not n:continue
        op,ch=edges(p,dag,scope)
        if op=='sum' or op=='same':
            for q in ch:push(q,n)
        elif op=='prod':
            x,y=ch
            push(x,n*eq[y])
            push(y,n*eq[x])
        elif op!='unit':
            pairs[op]=bounded(pairs[op]+n*eq[ch[0]])
    assert not outside
    multi=Counter(map(abs,z.signs.values()))
    assert all(v<=total and v%2==0 for v in pairs.values())
    return score,total,{j:pairs[abs(s)] for j,s in z.signs.items() if multi[abs(s)]==1}

