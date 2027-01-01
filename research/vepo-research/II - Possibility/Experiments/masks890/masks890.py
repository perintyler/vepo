from fixed888 import *
from itertools import combinations
from migration_check import require
from spectrum_circuit import Circuit
E=Path(__file__).parent

def indices(m):
    while m:
        b=m&-m
        yield b.bit_length()-1
        m^=b

def words(m):return (m.bit_length()+63)//64

class Masks(Compiler):
    def solve(self,variables,rows,depth=0):
        if len(variables)>8192:raise OverflowError('mask variables')
        self.ids=sorted(variables)
        self.bit={v:1<<i for i,v in enumerate(self.ids)}
        self.show=sum(self.bit[v] for v in self.visible)
        universe=set()
        w=self.work
        for row in sorted(rows):
            if len(row)>8:raise OverflowError('mask arity')
            require(len(row)>=2 and len(set(map(abs,row)))==len(row))
            for k in range(2,len(row)+1):
                for c in combinations(row,k):
                    w.charge('subsets',1)
                    if len(universe)>=8192 and c not in universe:raise OverflowError('mask rows')
                    universe.add(c)
        rowid={c:j for j,c in enumerate(sorted(universe))}
        self.scope=[]
        self.pos=defaultdict(int)
        self.drop={}
        self.inc=[]
        self.neighbors=[]
        for c,j in rowid.items():
            w.charge('primal',len(c)**2,2000000)
            scope=sum(self.bit[abs(t)] for t in c)
            w.charge('storage',words(scope)+3*len(c),2000000)
            self.scope.append(scope)
            for t in c:
                s=tuple(u for u in c if u!=t)
                self.drop[j,t]=(0,s[0]) if len(s)==1 else (1<<rowid[s],0)
                if len(s)>1:w.charge('storage',1+rowid[s]//64,2000000)
                self.pos[t]|=1<<j
        for i in self.ids:
            self.inc.append(self.pos[i]|self.pos[-i])
            self.neighbors.append({})
            w.charge('storage',words(self.inc[-1])*3,2000000)
        return self.visit((1<<len(variables))-1,sum(1<<rowid[c] for c in rows),0)

    def split(self,V,R):
        w=self.work
        parts=[]
        while V:
            todo=V&-V
            block=rows=0
            V^=todo
            while todo:
                first=todo&-todo
                j=first.bit_length()-1
                todo^=first
                block|=first
                rows|=self.inc[j]&R
                for k in indices((self.inc[j]&R)&~self.seen):
                    todo|=self.scope[k]&V
                    V&=~self.scope[k]
                self.seen|=rows
            parts.append((block,rows))
        return sorted(parts,key=lambda p:(-p[0].bit_count(),p[0]&-p[0]))

    def visit(self,V,R,d):
        if not V:
            require(not R)
            return UNIT
        if d>200:raise OverflowError('branch depth')
        w=self.work
        w['depth']=max(w['depth'],d)
        k=(V,R)
        if k not in self.memo:
            w.charge('memo',1,100000)
            w.charge('residual',words(V)+words(R),2000000)
            w.charge('components',V.bit_count())
            w.charge('visits',R.bit_count())
            w.charge('row_lanes',words(R)*V.bit_count())
            w.charge('var_lanes',words(V)*R.bit_count())
            self.seen=0
            parts=self.split(V,R)
            require(self.seen==R)
            self.memo[k]=self.build_masks(V,R,d,parts)
        return self.memo[k]

    def degree(self,j,R):
        mask=R&self.inc[j]
        cache=self.neighbors[j]
        if mask not in cache:
            self.work.charge('adjacency',1,100000)
            out=0
            for k in indices(mask):out|=self.scope[k]
            self.work.charge('storage',words(mask)+words(out),2000000)
            cache[mask]=out.bit_count()
        return cache[mask]

    def descend(self,V,R,t,d):
        stack=[t]
        fixed=set()
        w=self.work
        while stack:
            t=stack.pop()
            if -t in fixed:return None
            if t in fixed:continue
            fixed.add(t)
            bit=self.bit[abs(t)]
            require(bit&V)
            V^=bit
            mask=R&self.pos[-t]
            w.charge('shrinks',mask.bit_count()+1)
            w.charge('unit_lanes',words(R)*(1+mask.bit_count()))
            R&=~(self.pos[t]|self.pos[-t])
            for j in indices(mask):
                row,unit=self.drop[j,-t]
                if unit:stack.append(unit)
                else:R|=row
        edge=self.visit(V,R,d+1)
        if edge is not None:
            for t in sorted(fixed):
                edge=edge.moved(self.cost[t])
                if abs(t) in self.visible:edge=self.circuit.label(edge,t)
        return edge

    def build_masks(self,V,R,d,parts):
        if len(parts)>1:
            heap=[]
            for i,(S,T) in enumerate(parts):
                edge=self.visit(S,T,d+1)
                if edge is None:return None
                heap.append((S.bit_count(),i,edge))
            heapify(heap)
            while len(heap)>1:
                a,i,x=heappop(heap)
                b,j,y=heappop(heap)
                heappush(heap,(a+b,min(i,j),self.circuit.times(x,y)))
            return heap[0][2]
        j=max(indices(V&self.show or V),key=lambda i:self.degree(i,R))
        v=self.ids[j]
        a,b=[self.descend(V,R,t,d) for t in (-v,v)]
        if a is None or b is None:return a or b
        if v in self.visible:return self.circuit.plus(a,b)
        require(not a.proof and not b.proof)
        return UNIT.moved(min(a.shift,b.shift))

def checks():
    def run(n,rows):
        V=set(range(1,n+1))
        return Masks(Circuit(Budget()),V,Counter()).solve(V,rows)
    try:run(9,[tuple(range(1,10))])
    except OverflowError as exc:assert str(exc)=='mask arity'
    else:assert False
    for rows in [[(1,2),(1,2,3),(1,2,4)], [(-4,1,2),(-3,1,2),(1,2)]]:
        c=Circuit(Budget())
        e=Masks(c,set(range(1,5)),Counter()).solve(set(range(1,5)),rows)
        assert c.finish(e)=={0:12}

if __name__=='__main__':
    key=int(sys.argv[1])
    z,_,_,_,_,a,b=next(s for s in specs() if s[0]['key']==key)
    r=dict(key=key,tag='masks')
    checks()
    with patch('route_branch.Compiler',Masks):
        r['test']=test('degree')
        try:run_query(z,b,r)
        except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
    print(json.dumps(r,sort_keys=True))
