from pathlib import Path
from itertools import product
from collections import defaultdict
import json,sys
from effect_spectrum import Budget
from nearest_reduce import elimination_order
from repair_rules import holds,labels,valid,toggle
from attached_rules import TRUE
E=Path(__file__).parent

# All physical count, min size, min-size count, min churn, min-churn count
def plus(x,y):
    if x is None:return y
    n,a,b,c,d=x
    m,g,h,i,j=y
    return n+m,min(a,g),b+h if a==g else b if a<g else h,min(c,i),d+j if c==i else d if c<i else j

def times(x,y):
    n,a,b,c,d=x
    m,g,h,i,j=y
    return n*m,a+g,b*h,c+i,d*j

def put(w,z,k,value):
    if k not in z:w.charge('degree',1,2000000)
    value=plus(z.get(k),value)
    if value[0].bit_length()>8192:raise OverflowError('count')
    z[k]=value

from heapq import heapify,heappop,heappush

class Reuse:
    def __init__(self,w,extract):
        self.extract=extract
        self.work=w
        self.nodes=[None]
        self.width=[0]
        self.pool={}

    def gate(self,key,width):
        if key in self.pool:return self.pool[key]
        self.work.charge('gates',1,160000)
        self.pool[key]=len(self.nodes)
        self.nodes.append(key)
        self.width.append(width)
        return len(self.nodes)-1

    def fold(self,terms):
        heap=[(self.width[g],g) for g in terms]
        heapify(heap)
        while len(heap)>1:
            l,a=heappop(heap);r,b=heappop(heap)
            g=self.gate(('mul',min(a,b),max(a,b)),l+r)
            heappush(heap,(l+r,g))
        return heap[0][1] if heap else 0

    def product(self,args,d,size,delta):
        terms=[]
        for group,k,l,h in args:
            d+=k;size+=l;delta+=h
            terms.extend(group)
        self.work.charge('term_slots',len(terms),2000000)
        return tuple(sorted(terms)),d,size,delta

    def union(self,x,y):
        if x is None:return y
        offsets=tuple(map(min,x[1:],y[1:]))
        common=Counter(x[0])&Counter(y[0]) if self.extract else Counter()
        self.work.charge('pulled',sum(common.values()))
        def relative(q):
            terms=(Counter(q[0])-common).elements()
            return (self.fold(terms),*(k-h for k,h in zip(q[1:],offsets)))
        a,b=sorted([relative(x),relative(y)])
        width=max(self.width[g]+k for g,k,_,_ in (a,b))
        t=self.gate(('add',a,b),width)
        self.work.charge('term_slots',sum(common.values())+1,2000000)
        return tuple(sorted([*common.elements(),t])),*offsets

    def evaluate(self,terms):
        root=self.fold(terms)
        self.pool.clear()
        users=Counter()
        todo=[root]
        def inputs(key):
            return key[1:] if key[0]=='mul' else [q[0] for q in key[1:]]
        while todo:
            g=todo.pop()
            if g:
                for i in inputs(self.nodes[g]):
                    users[i]+=1
                    if users[i]==1:todo.append(i)
        live=sorted((users.keys()|{root})-{0})
        w=self.work
        arena={0:{0:(1,0,1,0,1)}}
        size=1
        for g in live:
            key=self.nodes[g]
            w.charge('live',128)
            w.charge('evaluated',1)
            peak=size+self.width[g]+1
            if peak>500000:raise OverflowError('live records')
            w['peak']=max(w['peak'],peak)
            out={}
            if key[0]=='mul':
                x,y=[arena[i] for i in key[1:]]
                w.charge('pairs',len(x)*len(y))
                for i,a in x.items():
                    for j,b in y.items():
                        put(w,out,i+j,times(a,b))
                del x,y
            else:
                for child,k,l,h in key[1:]:
                    w.charge('sums',len(arena[child]))
                    for j,v in arena[child].items():
                        put(w,out,k+j,times(v,(1,l,1,h,1)))
            assert 0 in out and self.width[g] in out
            arena[g]=out
            size+=len(out)
            for i in inputs(key):
                users[i]-=1
                if i and users[i]==0:size-=len(arena.pop(i))
        return arena[root]

def match(A,V,terms):
    # Match the conjunction of signed literals relative to the older endpoint.
    bits={}
    for t in terms:
        i=abs(t)
        if i not in V:
            if not holds(A,t):return None
        else:
            flip=not holds(A,t)
            if bits.setdefault(i,flip)!=flip:return None
    return bits

def supported(bag,guard,children,w):
    order=[]
    while bag:
        bit=bag&-bag
        order.append(bit)
        bag-=bit
    w.charge('priority',len(order)*len(guard))
    order.sort(key=lambda b:-sum(bool(m&b) for m,_ in guard))
    closing=[[] for _ in order]
    tables=[[] for _ in order]
    for masks,target in [(guard,closing),(children,tables)]:
        for m,z in masks:
            assert m
            target[max(k for k,b in enumerate(order) if b&m)].append((m,z))
    def descend(k,prefix):
        w.charge('partial',2)
        if k==len(order)-1:w.charge('assignment',2,2000000)
        for state in [prefix,prefix|order[k]]:
            w.charge('guard',len(closing[k]))
            if any(state&m==a for m,a in closing[k]):continue
            w.charge('join',len(tables[k]))
            if any((state&m) not in t for m,t in tables[k]):continue
            if k+1==len(order):yield state
            else:yield from descend(k+1,state)
    yield from descend(0,0)

from nearest_reduce import representatives
from collections import Counter
from route_components import closure
from nearest_reduce import Propagation
def contract(V,conditions,w):
    hard={tuple(sorted(-t if val else t for t,val in c.items())) for c,p in conditions if p is None}
    rows,remaining,fixed,rep=closure(hard,V,w)
    assert not fixed and set(rep)==V and all(rep[i]>0 for i in V)
    weight=Counter(rep.values())
    assert remaining==weight.keys()
    reduced=[({abs(t):t<0 for t in row},None) for row in sorted(map(sorted,rows))]
    P=Propagation(rows,w)
    costs=Counter()
    for bits,p in conditions:
        if p is None:continue
        terms={rep[i] if value else -rep[i] for i,value in bits.items()}
        if P.propagate(sorted(terms)) is None:
            w.charge('impossible',1)
            continue
        for t in sorted(terms):
            if len(terms)<=1:break
            if P.propagate([-t,*sorted(terms-{t})]) is None:
                terms.remove(t)
                w.charge('short',1)
        assert bool(set(t for t in terms if t>0))==any(bits.values())
        costs[tuple(sorted(terms))]+=p
    for terms,price in costs.items():
        if price:reduced.append(({abs(t):t>0 for t in terms},price))
    return weight,reduced

def minfill(V,scopes,w):
    g={i:set() for i in V}
    for t in scopes:
        for i in t:g[i].update(set(t)-{i})
    seq=[]
    while g:
        w.charge('ranking',sum(1+len(t)**2 for t in g.values()))
        def score(i):
            s=g[i]
            return len(s)**2-sum(len(g[j]&s)+1 for j in s),len(s),i
        i=min(g,key=score)
        nbr=g.pop(i)
        for j in nbr:
            g[j].discard(i)
            g[j].update(nbr-{j})
        seq.append(i)
    return seq

def solve(A,C,F,K,L,H,w,mode=3):
    filtering=True
    assert valid(A,F) and valid(C,F)
    dag=Reuse(w,mode&4)
    V={i for i in A if A[i]!=C[i]}
    scopes=set()
    conditions=[]
    costA=costC=0
    for row in F:
        w.charge('input',len(row),2000000)
        bits=match(A,V,(-i for i in row))
        if bits is None:continue
        if not bits:return None
        conditions.append((bits,None))
        scopes.add(tuple(sorted(bits)))
    for _,row,n in K:
        w.charge('input',len(row),2000000)
        bits=match(A,V,row)
        if bits is None:continue
        if not bits:
            costA+=n
            continue
        conditions.append((bits,n))
        scopes.add(tuple(sorted(bits)))
    weight={i:1 for i in V}
    if mode&1:
        weight,conditions=contract(V,conditions,w)
        V=set(weight)
        scopes={tuple(sorted(b)) for b,p in conditions}
    w['variables']=len(V)
    seq=minfill(V,scopes,w) if mode&2 else elimination_order(scopes,set(),{i:i for i in V},w,0)
    assert set(seq)==V
    bit={i:1<<j for j,i in enumerate(seq)}
    buckets=defaultdict(list)
    tables=defaultdict(list)
    def owner(mask):return (mask&-mask).bit_length()-1 if mask else len(V)
    hard=[]
    for bits,cost in conditions:
        mask=sum(bit[i] for i in bits)
        on=sum(bit[i] for i,b in bits.items() if b)
        if cost is None:hard.append((mask,on))
        buckets[owner(mask)].append((mask,on,cost))
    for j,i in enumerate(seq):
        local=buckets.pop(j,[])
        children=tables.pop(j,[])
        sep=0
        for mask,_,_ in local:sep|=mask
        for mask,_ in children:sep|=mask
        sep &= ~bit[i]
        width=sep.bit_count()
        w['width']=max(w['width'],width)
        if width>20:raise OverflowError('width')
        w['naive']+=2<<width
        assert owner(sep)>j
        dest={}
        tables[owner(sep)].append((sep,dest))
        w.charge('prechecks',len(hard))
        bag=sep|bit[i]
        guard=[(m,a) for m,a in hard if m&bag==m]
        prices=[(mask,on,price) for mask,on,price in local if price is not None]
        for state in supported(bag,guard,children if filtering else [],w):
            w.charge('live',1)
            rest=state&sep
            d=weight[i] if state&bit[i] else 0
            size=delta=0
            w.charge('conditions',len(prices))
            for mask,on,price in prices:
                active=state&mask==on
                if active:size+=price
                if active!=(on==0):delta+=price
            w.charge('lookup',len(children))
            choices=[]
            for mask,child in children:
                sub=child.get(state&mask)
                if not sub:break
                choices.append(sub)
            else:
                term=dag.product(choices,d,size,delta)
                if term[1]<=H:dest[rest]=dag.union(dest.get(rest),term)
        if not dest:return None
    g,d,sz,change=dag.product([t[0] for mask,t in tables[len(V)]],0,costA,costC)
    answer=None
    for k,x in dag.evaluate(g).items():
        if L<=k+d<=H:answer=plus(answer,times(x,(1,sz,1,change,1)))
    return answer

def case(key):
    def read(path):
        return next(z for z in map(json.loads,(E.parent/path).read_text().splitlines()) if z['key']==key)
    z=read('buffer881/data.log')
    proof=read('choose898/main.log')
    q=proof['size']['samples'][0]
    mid={i:i in q['selected'] for i in z['V']}
    j=q['split']
    A,C=[toggle(mid,{v for batch in steps for v in batch}) for steps in (q['steps'][:j],q['steps'][j:])]
    F=z['F']+proof['cuts']
    K=z['K']
    obs={i:g for i,(_,g,_) in enumerate(K)}
    assert all(valid(x,F) and labels(x,obs)==labels({i:i in b for i in x},obs) for x,b in zip([A,C],z['inputs']))
    d=sum(A[i]!=C[i] for i in A)
    assert d==proof['distance']
    return A,C,F,K,d//2,(d+1)//2,proof

if __name__=='__main__':
    key=int(sys.argv[1])
    A,C,F,K,L,H,proof=case(key)
    w=Budget()
    r=dict(key=key,filtering=int(sys.argv[2]),work=w,visible=proof['volume'])
    try:
        ans=solve(A,C,F,K,L,H,w,r['filtering'])
        r.update(answer=ans)
        baseline=next(z for z in map(json.loads,(E.parent/'bucket901/main.log').read_text().splitlines()) if z['key']==key)
        if 'answer' in baseline:assert list(ans)==baseline['answer']
        assert ans[0]>=proof['volume']
        for i,t in [(1,'size'),(3,'old')]:
            assert ans[i]==proof[t]['answer'][0] and ans[i+1]>=proof[t]['answer'][1]
    except OverflowError as exc:r['error']=str(exc)
    print(json.dumps(r,sort_keys=True))
