from array import array
from envelope783 import *
from collections import defaultdict
from effect_consensus import bounded

def endpoint(layer,a,b,sign,w):
    bounded(a*layer.total*len(layer.prices)+b*sum(layer.prices))
    c=layer.index.circuit
    def children(p):
        op,x,y,_=c.proofs[p]
        yield x.proof
        if op!='lit':yield y.proof
    fan=Counter(i for p in layer.needed for i in children(p))
    tables={0:{0:(0,0)}}
    for p in c.live:
        if p not in layer.needed:continue
        w.charge('live',1)
        op,x,y,base=c.proofs[p]
        table=tables[p]={}
        for j in layer.needed[p]:
            w.charge('states',1,2000000)
            if op=='lit':
                v,k=tables[x.proof][j]
                table[j]=v+a*layer.loss[y]+b*layer.cost[y],k+sign*layer.cost[y]
            elif op=='add':
                table[j]=min(tables[e.proof][j+base-e.shift] for e in (x,y)
                             if j+base-e.shift in tables.get(e.proof,{}))
            else:
                best=None
                for k,_,_ in c._blocks(x,y,j+base,w):
                    u,i=tables[x.proof][k-x.shift]
                    v,l=tables[y.proof][j+base-k-y.shift]
                    pt=(u+v,i+l)
                    if best is None or pt<best:best=pt
                table[j]=best
        for q in children(p):
            fan[q]-=1
            if q and not fan[q]:tables.pop(q,None)
    value,bill=tables[c.root.proof][layer.distance-c.root.shift]
    bill*=sign
    return bill,(value-b*bill)//a

def between(self,left,right,scale,work,probes,precision=61):
        assert 0<left<right
        cheap=endpoint(self,scale,right*self.total,-1,probes[0])
        close=endpoint(self,scale,left*self.total,1,probes[1])
        if cheap==close:return [(cheap[0]+self.fixed,cheap[1])]
        a,b=close[0]-cheap[0],cheap[1]-close[1]
        assert a>0 and b>0
        assert left*self.total*a<b*scale<right*self.total*a
        limit=bounded(a*cheap[1]+b*cheap[0])
        index=self.index
        required=set()
        upper=bounded(a*self.total*len(self.prices)+b*sum(self.prices))
        unit=1 << max(0,upper.bit_length()-precision)
        limit//=unit
        payment={s:(a*self.loss[s]+b*self.cost[s])//unit for s in set(self.loss)|set(self.cost)|{0}}
        sizes={0:1}
        def include(e):
            sizes[e.proof]=len(c.values[e.gate])
        c = index.circuit
        root = c.root.proof, self.distance-c.root.shift
        mins = {0:[0]}
        include(c.root)
        for p in c.live:
            op,x,y,_=c.proofs[p]
            include(x)
            if op!='lit':include(y)

        def arcs(p, j):
            op, x, y, shift = c.proofs[p]
            if op == "lit":
                if -y not in required and mins[x.proof][j]>=0:
                    yield (x.proof, j), None, y
            elif op == "add":
                for edge in (x, y):
                    k = j+shift-edge.shift
                    if 0<=k<len(mins[edge.proof]) and mins[edge.proof][k]>=0:
                        yield (edge.proof, k), None, 0
            else:
                start = max(0, j+1-len(c.values[y.gate]))
                stop = min(j+1, len(c.values[x.gate]))
                work.charge("pairs", stop-start)
                for k in range(start, stop):
                    if mins[x.proof][k]>=0 and mins[y.proof][j-k]>=0:
                        yield (x.proof, k), (y.proof, j-k), 0

        def score(x, y, s):
            children = mins[x[0]][x[1]] + (mins[y[0]][y[1]] if y else 0)
            return children+payment[s]

        # Inside scalar minima at the exact relative degree of each proof.
        for p in c.live:
            work.charge("live", 1)
            work.charge("slots",sizes[p],4000000)
            values = mins[p] = array('q',[-1])*sizes[p]
            for j in self.needed.get(p, ()):
                work.charge("states", 1, 2000000)
                low = min((score(*arc) for arc in arcs(p, j)), default=None)
                if low is not None:
                    values[j] = low
        if mins[root[0]][root[1]]<0:
            return None
        slack = limit-mins[root[0]][root[1]]
        if slack < 0:
            work["strict"] = 1
            return None

        # Each parent offers its remaining slack after paying for this split.
        room = defaultdict(dict)
        room[root[0]][root[1]] = slack
        for p in reversed(c.live):
            for j, delta in room.get(p, {}).items():
                for x, y, s in arcs(p, j):
                    child = delta+mins[p][j]-score(x, y, s)
                    if child < 0:
                        continue
                    for edge in (x, y):
                        if edge:
                            row = room[edge[0]]
                            k = edge[1]
                            if k not in row:
                                work.charge("use", 1, 2000000)
                            row[k] = max(child, row.get(k, 0))

        tables={(0,0):[(0,0)]}
        for p in c.live:
            if p not in room:continue
            work.charge('live',1)
            for j,delta in room[p].items():
                pool=[]
                for x,y,s in arcs(p,j):
                    if score(x,y,s)>delta+mins[p][j]:continue
                    lo=tables[x]
                    hi=tables[y] if y else [(self.cost[s],self.loss[s])]
                    n=len(lo)+len(hi)-1
                    work.charge('candidates',n)
                    if n+len(pool)>80000:raise OverflowError('pool')
                    pool.extend(product(lo,hi))
                assert pool
                work['peak']=max(work['peak'],len(pool))
                work.charge('sort',len(pool)*len(pool).bit_length())
                result=hull(pool)
                work.charge("trim",len(result))
                i=min(range(len(result)),key=lambda i:(scale*result[i][1]+right*self.total*result[i][0],-i))
                k=min(range(len(result)),key=lambda i:scale*result[i][1]+left*self.total*result[i][0])
                assert i<=k
                result=result[i:k+1]
                work.charge('vertices',len(result),2000000)
                work['largest']=max(work['largest'],len(result))
                tables[p,j]=result
        curve=tables[root]
        assert cheap in curve and close in curve
        return [(u+self.fixed,v) for u,v in curve if cheap[0]<=u<=close[0]]
