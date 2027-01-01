from collections import Counter
from itertools import product,combinations
from strength import plan,spans
C=Counter()
def peak(edges):return max(Counter(x for e in edges for x in e).values(),default=0)
for n in range(6):
    pairs=list(combinations(range(n),2))
    N=1<<len(pairs)
    def mask(edges):return sum(1<<pairs.index(tuple(sorted(e))) for e in edges)
    def graph(k):return [e for i,e in enumerate(pairs) if k>>i&1]
    def close(k):
        color=list(range(n))
        for a,b in graph(k):color=[color[a] if j==color[b] else j for j in color]
        return mask((a,b) for a,b in pairs if color[a]==color[b])
    closure=list(map(close,range(N)))
    for price in ([2] if n==5 else [1,2,3]):
        for demand in range(N):
            cost=[price*s.bit_count()+(demand&~p).bit_count() for s,p in enumerate(closure)]
            best=min(cost)
            wins=[i for i,v in enumerate(cost) if v==best]
            finest=N-1
            for s in wins:finest&=closure[s]
            solution=plan(graph(demand),price)
            assert solution.cost==best and closure[mask(solution.strong)]==finest
            assert peak(solution.strong)==min(peak(graph(i)) for i in wins)
            b=plan(graph(demand),price,balance=True)
            assert peak(b.strong+b.weak)==min(peak(graph(s)+graph(demand&~finest)) for s in wins if closure[s]==finest)
            w=[(i*3)%2 for i in range(n)]
            assert solution.evaluate(lambda a,b:w[a]==w[b],lambda a,b:w[b]-w[a])=={e:w[e[0]]==w[e[1]] for e in graph(demand)}
            C.update(graphs=1,candidates=N)
def transcripts(blocks,s,w,q):
    first={}
    for row in product(range(q),repeat=len(blocks)):
        code=tuple(row[b]-row[a] for a,b in s)+tuple(row[a]==row[b] for a,b in w)
        ans=all(row[i]==row[j] for i,j in combinations(range(len(blocks)),2) if blocks[i]==blocks[j])
        if first.setdefault(code,ans)!=ans:return False
    return True
pairs=list(combinations(range(3),2))
for blocks in [(0,0,0),(0,0,1),(0,1,0),(0,1,1),(0,1,2)]:
    for i,j in product(range(8),repeat=2):
        s,w=graph(i),graph(j)
        assert transcripts(blocks,s,w,7)==spans(blocks,s,w)
        C.update(transcripts=1)
for q in range(2,8):print(q,transcripts([0,0,1,1],[(0,2),(1,3)],[(0,3),(1,2)],q))
print(C)
