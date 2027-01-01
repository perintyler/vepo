from mates819 import *

def filter_edges(z,dag,scope,w):
    index={i:1<<j for j,i in enumerate(z.names)}
    multiple=sum(index[i] for i,n in Counter(map(abs,z.signs.values())).items() if n>1)
    yes=[0]
    no=[0]
    for p,(op,x,y) in enumerate(dag[1:],1):
        w.charge("mask",1,200000)
        if op=='lit':
            a,b=yes[x],no[x]
            if y>0:a|=index[y]
            else:b|=index[-y]
        elif op=='add':a,b=yes[x]&yes[y],no[x]&no[y]
        else:a,b=yes[x]|yes[y],no[x]|no[y]
        assert not a&b and not (a|b)&~scope[p]
        yes.append(a);no.append(b)
    def reject(q):
        i,j=q
        if i==j:return False
        w.charge("checks",1)
        bad=(yes[i]&no[j])|(no[i]&yes[j])
        return bad.bit_count()>1 or bool(bad&multiple)
    def children(p):
        op,ch=edges(p,dag,scope)
        if op=='sum':
            keep=tuple(q for q in ch if not reject(q))
            w.charge("pruned",len(ch)-len(keep))
            return op,keep
        return op,ch
    return children

def solve(z,w):
    score,top,dag,size,scope=family(z,w)
    get=filter_edges(z,dag,scope,w)
    root=top,top
    live=set()
    todo=[root]
    while todo:
        p=todo.pop()
        if p in live:continue
        w.charge("memo",1,500000)
        live.add(p)
        op,children=get(p)
        w.charge("links",len(children),2000000)
        todo.extend(children)
    order=sorted(live)
    del live
    eq={}
    for p in order:
        op,children=get(p)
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
        op,ch=get(p)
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

