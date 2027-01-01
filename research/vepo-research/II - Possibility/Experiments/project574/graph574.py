from ret573 import *
from heapq import heappop,heappush
from itertools import combinations
def min_fill(G, w, pins=(), rule='fill'):
    """Use number of absent neighbor pairs, degree, then integer ID."""
    G = {v: set(row) for v, row in G.items()}
    heap = []
    rank = {}

    def add(v):
        if v in pins:return
        N = G[v]
        d = len(N)
        w.charge('rank', d)
        score = d * (d - 1) - sum((len(G[i] & N) for i in N))
        entry = (score, d, v) if rule=='fill' else (d,score,v)
        rank[v] = entry
        heappush(heap, entry)
        w.charge('updates', 1, 1000000)
    for v in G:
        add(v)
    order = []
    width = []
    while len(G)>len(pins):
        while True:
            z = heappop(heap)
            v = z[2]
            if z == rank.get(v):
                break
        del rank[v]
        N = G.pop(v)
        order.append(v)
        width.append(len(N))
        affected = set(N)
        w.charge('pairs', len(N) ** 2)
        for i, j in combinations(sorted(N), 2):
            if i not in G[j]:
                affected.update(G[i] & G[j])
                G[i].add(j)
                G[j].add(i)
                w.charge('edges', 2, 1000000)
        for i in N:
            G[i].remove(v)
        for i in affected - {v}:
            add(i)
    return order,width,G



def simplify(V,R,w):
    # Binary implication closure. Replace mutually forcing signed literals.
    graph=defaultdict(set)
    for row in R:
        if len(row)==2:
            a,b=row
            graph[-a].add(b);graph[-b].add(a)
    def up(t):
        todo=[t];seen={t}
        for i in todo:
            w.charge('arcs',len(graph[i]))
            for j in graph[i]-seen:
                seen.add(j);todo.append(j)
        return seen
    reached={t:up(t) for i in V for t in [i,-i]}
    rep={}
    for i in V:
        if i in rep:continue
        comp={j for j in reached[i] if i in reached[j]}
        root=min(comp,key=abs)
        for j in comp:
            rep[j]=root if root>0 else -root
            rep[-j]=-rep[j]
        if root<0:
            for j in comp:rep[j]=-rep[j];rep[-j]=-rep[-j]
    forced=[]
    for i in V:
        if -i in reached[i]:forced.append(-i)
        if i in reached[-i]:forced.append(i)
    return rep,forced
def model(p,C,J,scc=True):
    w=Work()
    M=p.a.source|p.a.gates.keys()
    pins,R=simplify_units(C,w)
    V=M-set(map(abs,pins))
    rep={i:i for j in V for i in [j,-j]}
    rep.update({TRUE:TRUE,-TRUE:-TRUE})
    for t in pins:rep[t]=TRUE;rep[-t]=-TRUE
    if scc:
        for _ in range(20):
            sig,forced=simplify(V,R,w)
            if not forced and all(i==k for i,k in sig.items()):break
            rows=[]
            for row in R+[(i,) for i in forced]:
                S={sig[j] for j in row}
                if not any(-i in S for i in S):rows.append(tuple(sorted(S)))
            fixed,R=simplify_units(sorted(set(rows)),w)
            R=[tuple(row) for row in R]
            rep={i:sig.get(k,k) for i,k in rep.items()}
            rep={i:TRUE if k in fixed else -TRUE if -k in fixed else k for i,k in rep.items()}
            V=set(map(abs,rep.values()))-{TRUE}
        else:raise OverflowError('rounds')
    F=[(rep[r],rep[g],b,v) for _,_,r,g,b,v in p.chunks]
    terms=[tuple(sorted({F[j][0],F[j][1]}-{TRUE})) for j in J]
    assert all(-TRUE not in row and not any(-i in row for i in row) for row in terms)
    return V,sorted(set(R)),F,terms,rep,w
def graph(V,R,F,n):
    G={i:set() for i in V}
    for c in R+[(r,g) for r,g,b,v in F if n!=2*v and -TRUE not in (r,g)]:
        S=set(map(abs,c))-{TRUE}
        for i in S:G[i].update(S-{i})
    return G
def neighbors(G,P):
    left=G.keys()-P
    while left:
        Q=[min(left)]
        left.remove(Q[0])
        S=set()
        for i in Q:
            S.update(G[i]&P)
            for j in G[i]&left:Q.append(j);left.remove(j)
        yield len(Q),S

def main():
    p,_,info,rules,C,alarms,J=info573()
    for scc in [False,True]:
        V,R,F,T,rep,w=model(p,C,J,scc)
        G=graph(V,R,F,p.a.total)
        P={abs(t) for row in T for t in row}
        print('case',scc,len(V),len(R),len(P),len(set(T)),Counter(map(len,T)),dict(w))
        for mode in ['none','literal','terminal']:
            H={i:set(row) for i,row in G.items()}
            A=set()
            if mode=='literal':A=P
            if mode=='terminal':
                for k,row in enumerate(T,4000):
                    H[k]=set(map(abs,row));A.add(k)
                    for j in H[k]:H[j].add(k)
            sizes=list(neighbors(H,A))
            print('boundary',mode,len(sizes),sorted(((len(S),n) for n,S in sizes),reverse=True)[:5])
            for rule in ['fill','degree']:
                q=Work()
                try:
                    order,width,Z=min_fill(H,q,A,rule)
                    print('width',rule,max(width),sum(1<<v for v in width).bit_length(),sum(v>=18 for v in width),sum(map(len,Z.values()))//2,dict(q))
                except OverflowError as e:print('limit',str(e),dict(q))
if __name__=='__main__':main()
