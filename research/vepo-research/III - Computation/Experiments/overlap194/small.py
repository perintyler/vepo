from collections import Counter
from functools import cache
from itertools import product,combinations
cost=Counter()
def tick(k):
    assert cost['ops']<4000000
    cost['ops']+=1;cost[k]+=1
def witness(nodes,root,known):
    # Nodes >1, false 0 and true 1. SAT by backwards marking on a read-once diagram.
    choice={}
    @cache
    def possible(k):
        tick('sat')
        if k<2:return k==1
        b,kids=nodes[k]
        for j in ((known[b],) if b in known else range(len(kids))):
            tick('arc')
            if possible(kids[j]):
                choice[k]=j
                return True
        return False
    ok=possible(root)
    possible.cache_clear()
    if not ok:return None
    word={}
    k=root
    while k>1:
        tick('path')
        b,kids=nodes[k]
        if b not in known:word[b]=choice[k]
        k=kids[choice[k]]
    return word
def dispatch(forest,w):
    read={}
    unfinished=set(range(len(forest)))
    matches=[]
    history=[]
    while unfinished:
        trial=dict(read)
        chosen=[]
        plan={}
        for i in sorted(unfinished):
            word=witness(*forest[i],trial)
            if word is None:continue
            chosen.append(i)
            trial.update(word)
            plan.update(word)
        if not chosen:break
        history.append((len(chosen),len(plan)))
        for b in plan:
            assert b not in read
            tick('read')
            read[b]=w[b]
        for i in chosen:
            nodes,k=forest[i]
            while k>1:
                tick('check')
                b,kids=nodes[k]
                if b not in read:break
                k=kids[read[b]]
            if k<2:
                unfinished.remove(i)
                if k:matches.append(i)
    return sorted(matches),len(read),history
def direct(forest,w):
    seen=set()
    result=[]
    for i,(nodes,k) in enumerate(forest):
        while k>1:
            tick('direct')
            b,children=nodes[k];seen.add(b)
            k=children[w[b]]
        if k:result.append(i)
    return result,len(seen)
def diagram(values):
    nodes=[None,None]
    def rec(b,bits):
        if len(set(bits))==1:return bits[0]
        h=len(bits)//2
        x,y=rec(b+1,bits[:h]),rec(b+1,bits[h:])
        if x==y:return x
        t=(b,(x,y))
        if t not in nodes:nodes.append(t)
        return nodes.index(t)
    root=rec(0,values)
    return nodes,root
def width(g):
    nodes,k=g
    def depth(v):
        if v<2:return 0 if v else -1000
        return 1+max(map(depth,nodes[v][1]))
    return max(0,depth(k))
def confirm(F,W):
    s=max(sum(bits) for bits in zip(*[[int(bool(direct([g],x)[0])) for x in W] for g in F]))
    p=max(map(width,F))
    for x in W:
        ans,d,H=dispatch(F,x)
        assert ans==direct(F,x)[0] and d<=s*p*(p+1)//2
        assert all(z<=s for z,b in H) and sum(b>0 for _,b in H)<=p
for n in [1,2]:
    W=list(product(range(2),repeat=n))
    G=list(map(diagram,product(range(2),repeat=len(W))))
    for F in product(G,repeat=3):confirm(F,W)
    print('all triples',n,len(G)**3,cost)
def cube(d):
    G=[None,None]
    k=1
    for b,v in sorted(d.items(),reverse=True):
        G.append((b,tuple(k if i==v else 0 for i in [0,1])))
        k=len(G)-1
    return G,k
for n in (8,16,32,64,128):
    l=(n-1).bit_length()
    F=[cube(dict([(i,1)]+[(n+j,int(bit)) for j,bit in enumerate(f'{i:0{l}b}')])) for i in range(n)]
    for i in [0,n-1]:
        for value in [0,1]:
            x=[value]*n+list(map(int,f'{i:0{l}b}'))
            a,d,H=dispatch(F,x)
            b,e=direct(F,x)
            assert a==b and d<=l+2
            print('address',n,i,value,d,e,H)
for n in (2,8,32):
    F=[cube({i:1}) for i in range(n)]
    for x in [[0]*n,[1]*n]:
        a,d,H=dispatch(F,x)
        assert a==direct(F,x)[0] and d==n
        print('overlap',n,x[0],d,H)
print(cost)
