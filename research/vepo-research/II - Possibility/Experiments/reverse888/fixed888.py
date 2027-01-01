from migration_check import require
from strict886 import *
from route_branch import Compiler,partition
from route_address import pins
from spectrum_circuit import UNIT
from unittest.mock import patch
from heapq import heappop,heappush,heapify
from collections import defaultdict
E=Path(__file__).parent

def sequence(V,rows,visible,w,tag):
    order=elimination_order(rows,visible,{v:v for v in V},w,None)
    pos={i:j for j,i in enumerate(order)}
    graph={i:set() for i in V}
    for row in rows:
        w.charge('pregraph',len(row)**2,2000000)
        vs=set(map(abs,row))
        for i in vs:graph[i].update(vs-{i})
    tree={i:set() for i in V}
    bags={}
    roots=[]
    for i in order:
        rest=graph.pop(i)
        w.charge('filled',len(rest)**2,2000000)
        w['width']=max(w['width'],len(rest))
        bags[i]=rest|{i}
        if rest:
            parent=min(rest,key=pos.get)
            tree[i].add(parent)
            tree[parent].add(i)
        else:roots.append(i)
        for j in rest:
            graph[j].remove(i)
            graph[j].update(rest-{j})
    if tag=='reverse':return {i:-pos[i] for i in V}
    assert tag=='centroid'
    result={}
    dead=set()
    def walk(root):
        todo=[root]
        parent={root:None}
        for i in todo:
            for j in sorted(tree[i]-dead):
                if j not in parent:
                    parent[j]=i;todo.append(j)
        sizes={}
        measure={}
        for i in reversed(todo):
            w.charge('forest',len(tree[i])+1)
            parts=[sizes[j] for j in tree[i]-dead if parent[j]==i]
            sizes[i]=1+sum(parts)
            measure[i]=max(parts+[len(todo)-sizes[i]])
        best=min(todo,key=lambda i:(measure[i],-pos[i]))
        dead.add(best)
        for j in sorted(bags[best],key=pos.get,reverse=True):result.setdefault(j,len(result))
        for j in sorted(tree[best]-dead):walk(j)
    for root in roots:walk(root)
    assert set(result)==V
    return result

class Prior(Compiler):
    tag='degree'
    def build(self,variables,rows,depth):
        if depth==0 and self.tag!='degree':
            self.sequence=sequence(variables,rows,self.visible,self.work,self.tag)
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

        pivot = min((variables & self.visible) or variables, key=(lambda i: (-len(graph[i]), i)) if self.tag=="degree" else self.sequence.get)
        low, high = [self.branch(variables, rows, t, depth) for t in (-pivot, pivot)]
        if low is None or high is None:
            return low or high
        if pivot in self.visible:
            return self.circuit.plus(low, high)
        # Hidden alternatives are witnesses of one empty output, even on ties.
        require(not low.proof and not high.proof)
        return UNIT.moved(min(low.shift, high.shift))



def test(tag):
    from random import Random
    rng=Random(888)
    seen=0
    for j in range(75):
        V=list(range(1,6))
        x=dict.fromkeys(V,False)
        def term():return tuple(rng.choice([-1,1])*rng.choice(V) for _ in range(rng.randint(1,3)))
        rows={c for c in [term() for _ in range(6)] if valid(x,[c])}
        obs={i:term() for i in range(rng.randrange(8))}
        chunks=[(0,q,1) for q in obs.values()]
        z=BranchSpectrum(x,pins(x),rows,{},chunks)
        oracle={}
        for vals in product([True,False],repeat=5):
            y=dict(zip(V,vals))
            if valid(y,rows):
                pat=frozenset(labels(y,obs)^labels(x,obs))
                oracle[pat]=min(sum(vals),oracle.get(pat,6))
        assert z.counts==Counter(oracle.values())
        for active,d in oracle.items():
            assert z.address(active,Budget())[0]==d
            seen+=1
    return seen

if __name__=='__main__':
    tag=Prior.tag=sys.argv[1]
    key=int(sys.argv[2])
    z,_,_,_,_,a,b=next(s for s in specs() if s[0]['key']==key)
    r=dict(key=key,tag=tag)
    with patch('route_branch.Compiler',Prior):
        r['test']=test(tag)
        try:run_query(z,b,r)
        except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
    print(json.dumps(r,sort_keys=True))
