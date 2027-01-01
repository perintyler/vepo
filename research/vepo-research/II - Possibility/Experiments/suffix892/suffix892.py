from bisect891 import *
from route_address import intersection,interval_order
from route_components import closure
from effect_spectrum import EffectSpectrum,formula
from repair_rules import toggle
from effect_prices import witness
from itertools import accumulate
E=Path(__file__).parent

class Direction(EffectSpectrum):
    def __init__(self,start,end,rows,chunks,reverse,work):
        self.work=work
        raw,pay,flags=formula(start,pins(start),rows,{},chunks,work)
        require(pay==set(start))
        simple,V,fixed,rep=closure(raw,pay|set(flags),work)
        self.signs={j:rep[i] for i,j in flags.items() if i in rep}
        self.visible=set(map(abs,self.signs.values()))
        self.on={j for i,j in flags.items() if i in fixed}
        cost=Counter()
        constant=0
        for i in pay:
            s=-1 if reverse and start[i]!=end[i] else 1
            if i in rep:cost[s*rep[i]]+=1
            else:
                require(i in fixed or -i in fixed)
                constant+=int(s*i in fixed)
        self.circuit=Circuit(work)
        compiler=Nested(self.circuit,self.visible,cost)
        compiler.mode='path'
        edge=compiler.solve(V,frozenset(tuple(sorted(c)) for c in simple))
        require(edge is not None)
        del compiler
        self.counts=self.circuit.finish(edge.moved(constant))

def structure(c,p):
    op,a,b,_=c.proofs[p]
    return op,a.proof,b if op=='lit' else b.proof

class Index:
    def __init__(self,start,end,rows,chunks,low,high,out):
        require(pins(start)&pins(end)<=rows)
        self.D=sum(start[i]!=end[i] for i in start)
        require(0<=low<=high<=self.D)
        self.bounds=high,self.D-low
        self.donor=labels(start,{j:q for j,(_,q,_) in enumerate(chunks)})
        w=out.setdefault('proof',Budget())
        self.order,self.rep=interval_order(start,rows,chunks,w)
        self.dirs=[Direction(start,end,rows,chunks,i,out.setdefault(t,Budget()))
                   for i,t in enumerate(('left','right'))]
        self.X,self.Y=self.dirs
        require(self.X.signs==self.Y.signs and self.X.on==self.Y.on)
        self.cs=tuple(z.circuit for z in self.dirs)
        c,d=self.cs
        require(c.root.proof==d.root.proof and c.live==d.live)
        for p in c.live:
            w.charge('align',1)
            require(structure(c,p)==structure(d,p))
        self.n=out['volume']=intersection(*[(sum(z.counts.values()),sum(n for j,n in z.counts.items() if j<=limit))
                                            for z,limit in zip(self.dirs,self.bounds)])

    def accept(self,active,w):
        changes=set(active)^self.donor
        signs={s if j in changes else -s for j,s in self.X.signs.items()}
        require(self.X._expand(signs)==changes)
        c=self.cs[0]
        yes={0}
        for p in c.live:
            w.charge('accept',1)
            op,x,y=structure(c,p)
            if op=='add':require(x not in yes or y not in yes)
            if ((x in yes or y in yes) if op=='add' else
                x in yes and y in (signs if op=='lit' else yes)):yes.add(p)
        require(c.root.proof in yes)
        return yes

    def walk(self,rank,out,active=None):
        inverse=active is not None
        if not inverse and (type(rank)!=int or not 0<=rank<self.n):raise ValueError('rank')
        w=out.setdefault('walk',Budget())
        yes=self.accept(active,w) if inverse else None
        ws=[out.setdefault(t,Budget()) for t in ('forward','reverse')]
        paid=[0,0]
        def extend(i,e,suffix):
            shift,y=suffix
            x=self.cs[i].values[e.gate]
            if x==[1] or y==[1]:return shift+e.shift,(y if x==[1] else x)
            b=ws[i]
            b.charge('live',1)
            b.charge('pairs',len(x)*len(y))
            b.charge('coefficients',len(x)+len(y)-1,2000000)
            row=[0]*(len(x)+len(y)-1)
            for j,a in enumerate(x):
                if a:
                    for k,n in enumerate(y):row[j+k]+=a*n
            require(max(row).bit_length()<=8192)
            return shift+e.shift,row
        def sub(i,e,suffix):
            shift,y=suffix
            x=self.cs[i].values[e.gate]
            b=ws[i]
            b.charge('coefficients',1+len(y),2000000)
            b.charge('slice',len(x)+len(y))
            prefix=list(accumulate(y,initial=0))
            limit=self.bounds[i]-paid[i]-e.shift-shift
            return sum(x)*prefix[-1],sum(n*prefix[min(len(y),max(0,limit-j+1))] for j,n in enumerate(x))
        skipped=0
        remaining=self.n
        stack=[(tuple(c.root for c in self.cs),((0,[1]),(0,[1])))]
        signs=set()
        while stack:
            w.charge('select',1)
            edges,tail=stack.pop()
            p=edges[0].proof
            if not p:
                for i in range(2):paid[i]+=edges[i].shift
                continue
            a,b=[],[]
            for i,c in enumerate(self.cs):
                op,x,y,base=c.proofs[p]
                a.append(x);b.append(y)
                paid[i]+=edges[i].shift-base
            if op=='mul':
                stack.append((b,tail))
                stack.append((a,[extend(i,b[i],tail[i]) for i in range(2)]))
            elif op=='lit':
                require(b[0] not in signs and -b[0] not in signs)
                signs.add(b[0])
                stack.append((a,tail))
            else:
                left=intersection(*(sub(i,a[i],tail[i]) for i in range(2)))
                require(0<=left<=remaining)
                choose=(a[0].proof in yes) if inverse else rank-skipped<left
                if choose:remaining=left
                else:remaining-=left;skipped+=left
                stack.append((a if choose else b,tail))
        require(remaining==1 and (inverse or rank==skipped))
        changes=self.X._expand(signs)
        result=self.donor^changes
        if inverse:require(set(active)==result)
        for i,z in enumerate(self.dirs):
            require(z.address(changes,w)[0]==paid[i]<=self.bounds[i])
        out.update(rank=skipped,active=sorted(result),lo=paid[0],hi=self.D-paid[1])
        return result

def physical_at(index,start,end,rows,chunks,out):
    active=set(out['active'])
    distance=index.D
    order,rep=index.order,index.rep
    lo,hi=out['lo'],out['hi']
    low=distance-index.bounds[1]
    high=index.bounds[0]
    target = max(low, lo)
    require(target <= min(high, hi))
    out.update(active=sorted(active), lo=lo, hi=hi, target=target)
    obs = {j: q for j, (_, q, _) in enumerate(chunks)}

    def physical(source, degree):
        _, before, after, work = witness(source, pins(source), rows, {}, chunks,
                                          labels(source, obs) ^ active, degree)
        require(before == source and valid(after, rows) and labels(after, obs) == active)
        return after, work

    first, out["minwork"] = physical(start, lo)
    last, out["maxwork"] = physical(end, distance-hi)
    groups = defaultdict(set)
    for i in start:
        if first[i] != last[i]:
            groups[rep[i] if last[i] != start[i] else -rep[i]].add(i)
    require(set(groups) <= set(order))
    for t in order:
        if sum(start[i] != first[i] for i in start) == target:
            break
        if t in groups:
            first = toggle(first, groups[t])
            require(valid(first, rows) and labels(first, obs) == active)
    require(sum(start[i] != first[i] for i in start) == target)
    return first
