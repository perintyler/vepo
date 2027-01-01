"""Independent bounded model. Vertices in increasing topological order, arbitrary lexical order."""
from collections import deque, Counter
from itertools import product
import json

def matrix(g):
    d = [[0 if i == j else 1 if j in p else 1000 for j in range(len(g))] for i,p in enumerate(g)]
    for k in range(len(g)):
        for row in d:
            for j in range(len(g)):
                row[j] = min(row[j], row[k]+d[k][j])
    return d

def oracle(g,d,ids,rank):
    heads = tuple(dict.fromkeys(i for i in ids if all(i==j or d[j][i]>=1000 for j in ids)))
    def best(xs):
        if len(xs)<2: return None
        return min(((sum(d[x][v] for x in xs),rank[v],v) for v in range(len(g))
                    if all(d[x][v]<1000 for x in xs)),default=(None,None,None))[2]
    return heads,best(heads),best(ids)

def stream(g,ids,rank,cut=None):
    counts=Counter(ids)
    if len(counts)==1:
        return (tuple(counts),None,ids[0] if len(ids)>1 else None),0,False
    parents={}
    strict=set()
    todo=list(counts)
    known=set(todo)
    stop=False
    for v in todo:
        if cut and cut(v,todo,parents):
            stop=True
            break
        parents[v]=g[v]
        for p in g[v]:
            strict.add(p)
            if p not in known:
                known.add(p)
                todo.append(p)
    heads=tuple(x for x in counts if x not in strict)
    def score(weights):
        if len(weights)<2: return None
        hits=Counter()
        total=Counter()
        for x,m in weights.items():
            q=deque([(x,0)])
            seen={x}
            while q:
                v,n=q.popleft()
                hits[v]+=1
                total[v]+=m*n
                for p in parents.get(v,()):
                    if p not in seen:
                        seen.add(p)
                        q.append((p,n+1))
        return min(((total[v],rank[v],v) for v,f in hits.items() if f==len(weights)),default=(0,0,None))[2]
    return (heads,score(Counter(heads)),score(counts)),len(parents),stop

def old_reads(g,ids,heads):
    def bfs(v,goal=None):
        todo=[v]
        seen={v}
        for i,x in enumerate(todo,1):
            for p in g[x]:
                if p==goal: return True,i
                if p not in seen:
                    seen.add(p)
                    todo.append(p)
        return False,len(todo)
    total=0
    for i,v in enumerate(ids):
        for j,w in enumerate(ids):
            if v==w:
                if j<i: break
                continue
            yes,k=bfs(w,v)
            total+=k
            if yes: break
    if len(heads)>1: total+=sum(bfs(v)[1] for v in heads)
    return total

def graphs(n):
    for mask in range(1<<(n*(n-1)//2)):
        yield tuple(tuple(j for j in range(i) if mask >> (i*(i-1)//2+j)&1) for i in range(n))

def check(cut=None):
    rank=(4,0,2,1,3)
    stats=Counter()
    for g in graphs(5):
        d=matrix(g)
        stats['graphs']+=1
        for n in range(1,5):
            for ids in product(range(5),repeat=n):
                expected=oracle(g,d,ids,rank)
                got,reads,stop=stream(g,ids,rank,cut)
                assert got==expected,(g,ids,got,expected)
                stats['lists']+=1
                stats['nonconstant']+=len(set(ids))>1
                stats['cut']+=stop
                stats['old_planner_queries']+=old_reads(g,ids,expected[0])
                stats['new_planner_queries']+=reads
                stats['no_common_core']+=len(expected[0])>1 and expected[1] is None
                stats['raw_different_from_distinct']+=len(set(ids))>=2 and oracle(g,d,tuple(dict.fromkeys(ids)),rank)[2]!=expected[2]
    print(json.dumps(stats,sort_keys=True))
    for name,g,ids in [('single',((),),(0,)),('unrelated',((),)*8,tuple(range(8))),
                        ('fork', ((),)+tuple((v-1,) for v in range(1,64))+((63,),)*8,tuple(range(64,72))),
                        ('stack',((),)+tuple((v-1,) for v in range(1,64)),tuple(range(56,64)))]:
        got,r,stop=stream(g,ids,list(range(len(g))),cut)
        print(name,old_reads(g,ids,got[0]),r,stop,got)
if __name__=='__main__': check()
