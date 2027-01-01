from itertools import permutations,product
from dataclasses import dataclass
from collections import Counter
@dataclass
class Edge:
    parent:int
    start:int
    end:int
    literal:int|None
    known:bool|None=None
def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))
def fixture(words):
    # Only for the oracle. Native saved binding already has this topology.
    nodes=[]; leaves=[None]*len(words); L=len(words[0])
    def build(ids,p,at,literal):
        stop=min((lcp(words[ids[0]],words[i]) for i in ids[1:]),default=L)
        u=len(nodes);nodes.append(Edge(p,at,stop,literal))
        if stop==L:
            assert len(ids)==1; leaves[ids[0]]=u;return
        groups={}
        for i in ids:groups.setdefault(words[i][stop],[]).append(i)
        assert len(groups)>1
        for ch,g in groups.items():build(g,u,stop+1,ch)
    build(list(range(len(words))),-1,0,None)
    assert len(nodes)<=2*len(words)-1
    return nodes,leaves
def trial(words,accept,domain,orders=None):
    nodes,leaves=fixture(words); L=len(words[0])
    assert len(accept)==L
    stats=Counter(nodes=len(nodes),versions=len(words),length=L)
    relevant=[L]*(L+1)
    for j in range(L-1,-1,-1):relevant[j]=j if domain-accept[j] else relevant[j+1]
    # Optional separate membership oracle model. Do not use the skip table in it.
    pairs={}
    def scan(i,start,end,policy):
        j=relevant[start]
        while j<end:
            stats[policy]+=1
            if words[i][j] not in accept[j]:return j
            j=relevant[j+1]
        return end
    if orders is None:orders=range(len(words))
    history=[]; results={}; active=set(); inherited=set()
    for i in orders:
        x=words[i]
        truth=next((j for j,c in enumerate(x) if c not in accept[j]),L)
        u=leaves[i];path=[]
        while u>=0 and nodes[u].known is None:
            path.append(u);u=nodes[u].parent
        ok=u<0 or nodes[u].known
        if not history:
            assert truth==L
            inherited.update(path)
            pairs.update({k:True for k in enumerate(x)})
        for t in reversed(path):
            n=nodes[t]; active.add(t); stats['links']+=1
            if history and ok:
                for j in range(n.start-(n.literal is not None),n.end):
                    c=x[j] if j>=n.start else n.literal
                    assert c==x[j]
                    if (j,c) not in pairs:
                        stats['oracle']+=1
                        pairs[j,c]=c in accept[j]
                    if not pairs[j,c]:break
                if n.literal is not None and relevant[n.start-1]==n.start-1:
                    stats['literal']+=1
                    ok=n.literal in accept[n.start-1]
                if ok:ok=scan(i,n.start,n.end,'unary')==n.end
            n.known=ok
        assert ok==(truth==L)
        if history:
            assert scan(i,0,L,'fresh')==truth
            for name,prior in [('previous',history[-1:]),('best',history)]:
                shared,a=max((lcp(x,words[j]),j) for j in prior)
                stop=results[a] if results[a]<shared else scan(i,shared,L,name)
                assert stop==truth
        results[i]=truth;history.append(i);stats['accepted']+=ok
    assert stats['links']==len(active)
    bound=sum(relevant[j]==j for t in active-inherited for j in range(nodes[t].start,nodes[t].end))
    assert stats['unary']<=bound
    if stats['accepted']==len(history):
        assert stats['unary']==bound
        assert stats['unary']+stats['literal']==stats['best']
        assert stats['oracle']==len(set(k for i in history for k in enumerate(words[i])))-L
    return stats
def small():
    counts=Counter()
    for n in range(1,5):
        for words in permutations(list(product(range(2),repeat=3)),n):
            a=words[0]
            for masks in product(*[({c},{0,1}) for c in a]):
                for alphabet in ({0,1},{0,1,2}):
                    r=trial(words,masks,alphabet)
                    counts['orders']+=1;counts['demands']+=n;counts['all']+=r['accepted']==n
            if n==4:
                for order in ((3,1,3),(2,0,1),(0,2,1,0),(1,1)):
                    trial(words,[{0,1}]*3,{0,1,2},order)
                    counts['subsets']+=1;counts['demands']+=len(order)
    print('tiny',dict(counts))
def families():
    prefix='package p\n'+''.join('var Fixed%d = %d\n'%(i,i) for i in range(64))
    tails=[f'var X{i:06b} = 2\n' for i in range(64)]
    end=[prefix+s for s in tails]
    yield 'late',end,False
    yield 'early',[s[::-1] for s in end],False
    yield 'binary',[f'{i:06b}' for i in range(64)],False
    yield 'alternating',[str(i%2)+prefix+tails[i] for i in range(64)],False
    yield 'disjoint',[chr(i+33)+prefix for i in range(64)],False
    yield 'reject',[chr(i+33)+prefix for i in range(64)],True
    yield 'unary_reject',[str(i//4)+str(i%4)+'a'*512+str(i) for i in range(10)],True
if __name__=='__main__':
    small()
    for tag,words,bad in families():
        words=[s.encode('ascii') for s in words];assert len(set(map(len,words)))==1
        masks=[set(t) for t in zip(*words)]
        if bad:masks=[{c} for c in words[0]]
        stats=trial(words,masks,set(range(1,128)))
        print(tag,' '.join(f'{k}={stats[k]}' for k in 'versions length accepted nodes links fresh previous best literal unary oracle'.split()))

