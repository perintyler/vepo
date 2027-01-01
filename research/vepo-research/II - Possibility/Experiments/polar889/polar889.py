from fixed888 import *
from migration_check import require
E=Path(__file__).parent

def pivot_core(g,visible,w,tag):
    candidates=(g.keys() & visible) or g.keys()
    def base(i):return -len(g[i]),i
    if tag=='pure':return min(candidates,key=base)
    w.charge('core',sum(1+len(v) for v in g.values()))
    if tag=='core':
        deg={i:len(v) for i,v in g.items()}
        stack=[i for i in g if deg[i]==1]
        while stack:
            i=stack.pop()
            if deg[i]==0:continue
            deg[i]=0
            for j in g[i]:
                if deg[j]>0:
                    deg[j]-=1
                    if deg[j]==1:stack.append(j)
        return min(candidates,key=lambda i:(-deg[i],base(i)))
    assert tag in ('block','seam')
    tin={}
    low={}
    edges=[]
    best={}
    largest={}
    def visit(i,p,d):
        if d>500:raise OverflowError('block depth')
        low[i]=tin[i]=len(tin)
        for j in sorted(g[i]):
            if j not in tin:
                top=len(edges)
                edges.append((i,j))
                visit(j,i,d+1)
                low[i]=min(low[i],low[j])
                if low[j]>=tin[i]:
                    deg=Counter(v for pair in edges[top:] for v in pair)
                    del edges[top:]
                    for t,n in deg.items():
                        score=len(deg),n
                        best[t]=max(best.get(t,(0,0)),score)
                        largest[t]=largest.get(t,0)+int(len(deg)>2)
            elif p!=j and tin[j]<tin[i]:
                low[i]=min(low[i],tin[j])
                edges.append((i,j))
    visit(min(g),None,0)
    assert len(tin)==len(g) and not edges
    return max(candidates,key=lambda i:(largest.get(i,0) if tag=='seam' else 0,best.get(i,(0,0)),len(g[i]),-i))

class Clean(Compiler):
    tag='pure'
    def solve(self,variables,rows,depth=0):
        extra=0
        while variables-self.visible:
            self.work.charge('dominance',len(variables)+sum(map(len,rows)))
            occurs={t for c in rows for t in c}
            fixed={t for i in variables-self.visible for t in (i,-i)
                   if -t not in occurs and (self.cost[t],t)<=(self.cost[-t],-t)}
            if not fixed:break
            extra+=sum(self.cost[t] for t in fixed)
            variables=variables-set(map(abs,fixed))
            rows=frozenset(c for c in rows if fixed.isdisjoint(c))
        e=super().solve(variables,rows,depth)
        return e.moved(extra) if e is not None else None

    def build(self, variables, rows, depth):
        graph, parts = partition(variables, rows, self.work)
        if len(parts) > 1:
            owner = {i: j for j, block in enumerate(parts) for i in block}
            sub = defaultdict(set)
            for row in rows:
                sub[owner[abs(row[0])]].add(row)
            heap = []
            for j, block in enumerate(parts):
                edge = self.solve(block, frozenset(sub[j]), depth+1)
                if edge is None:
                    return None
                heap.append((len(block), j, edge))
            heapify(heap)
            while len(heap) > 1:
                a, i, x = heappop(heap)
                b, j, y = heappop(heap)
                heappush(heap, (a+b, min(i, j), self.circuit.times(x, y)))
            return heap[0][2]

        pivot = pivot_core(graph,self.visible,self.work,self.tag)
        low, high = [self.branch(variables, rows, t, depth) for t in (-pivot, pivot)]
        if low is None or high is None:
            return low or high
        if pivot in self.visible:
            return self.circuit.plus(low, high)
        # Hidden alternatives are witnesses of one empty output, even on ties.
        require(not low.proof and not high.proof)
        return UNIT.moved(min(low.shift, high.shift))



if __name__=='__main__':
    tag=Clean.tag=sys.argv[1]
    key=int(sys.argv[2])
    z,_,_,_,_,a,b=next(s for s in specs() if s[0]['key']==key)
    r=dict(key=key,tag=tag)
    with patch('route_branch.Compiler',Clean):
        r['test']=test(tag)
        try:run_query(z,b,r)
        except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
    print(json.dumps(r,sort_keys=True))
