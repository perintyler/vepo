from collections import Counter,defaultdict
from itertools import combinations
from heapq import heappush,heappop,heapify
from alignment import Budget,distance
from synthesis import _group
from line_edits import _lines
from split import Split

def idx(i):
    return 1<<(i-1)
def bits(x):
    while x:
        a=x&-x
        yield a
        x-=a

def reduce(n,rules,work):
    adj={i:set() for i in range(1,n+1)}
    for c in rules:
        if len(c)==2: adj[-min(c)].add(max(c))
    reach={}
    for v in adj:
        s={v}
        q=[v]
        while q:
            u=q.pop()
            work['visits']+=len(adj[u])
            assert work['visits']<=5000000
            for w in adj[u]:
                if w not in s:
                    s.add(w)
                    q.append(w)
        reach[v]=s
    rep={v:min(w for w in reach[v] if v in reach[w]) for v in adj}
    members=defaultdict(int)
    for v,r in rep.items(): members[idx(r)]|=idx(v)
    dag={r:{rep[v] for v in reach[r]}-{r} for r in set(rep.values())}
    reduced=set()
    for v,s in dag.items():
        cover=s-set().union(*(dag[w] for w in s))
        reduced.update((-v,w) for w in cover)
    for c in rules:
        if len(c)==2: continue
        if any(v in reach[-u] for u in c if u<0 for v in c if v>0): continue
        reduced.add(tuple(sorted({rep[abs(v)]*(1 if v>0 else -1) for v in c})))
    work.update(dict(reps=len(members),rules=len(reduced)))
    return rep,dag,dict(members),sorted(reduced)

def scope(c):
    return sum({idx(abs(v)) for v in c})

def score(q,z,rep,dag,terms,work,budget):
    group=sorted({rep[b.bit_length()] for b,_ in q if b})
    assert len(group)<=12
    k=len(group)
    work['vectors']+=1<<k
    assert work['vectors']<=8000
    vals=[]
    for m in range(1<<k):
        chosen={group[i] for i in range(k) if (m>>i)&1}
        seq=[x for b,w in q for x in w[bool(b and rep[b.bit_length()] in chosen)]]
        vals.append(distance(seq,z,budget))
        assert budget.rows<=1000000 and budget.blocks<=160000000
    for i in range(k):
        for m in range(1<<k):
            if m&(1<<i): vals[m]-=vals[m^(1<<i)]
    for m,c in enumerate(vals):
        if not c: continue
        sel={group[i] for i in range(k) if m>>i&1}
        key=sum(idx(u) for u in sel if not any(u in dag[v] for v in sel))
        terms[key]+=c
    return sum(idx(i) for i in group)

def order(members,scopes):
    adj={v:set() for v in members}
    pairs=0
    for s in scopes:
        for v,w in combinations(bits(s),2):
            adj[v].add(w)
            adj[w].add(v)
            pairs+=1
            if pairs>5000000: raise OverflowError('scope')
    queue=[(len(s),v) for v,s in adj.items()]
    heapify(queue)
    seq=[]
    width=0
    rows=0
    while adj:
        d,v=heappop(queue)
        if v not in adj or len(adj[v])!=d: continue
        seq.append(v)
        width=max(width,d)
        rows+=1<<(d+1)
        neighbors=adj.pop(v)
        pairs+=d*(d-1)//2
        if pairs>5000000: raise OverflowError('fill')
        for w in neighbors:
            adj[w].update(neighbors)
            adj[w].discard(w)
            adj[w].remove(v)
            heappush(queue,(len(adj[w]),w))
    return seq,(width,rows,pairs)

def prepare(f,t):
    work=Counter()
    rep,dag,members,rules=reduce(len(f.gains),f.clauses,work)
    terms=Counter()
    s=Split()
    budget=Budget()
    original=[]
    segments=[]
    for p,q in _group(f,t).items():
        original.append(sum({idx(rep[b.bit_length()]) for b,_ in q if b}))
        for sub,z in s.split(q,_lines(t.get(p,b''))):
            segments.append(score(sub,z,rep,dag,terms,work,budget))
    terms={v:c for v,c in terms.items() if c}
    print('discovery',s.work,budget,work,Counter(m.bit_count() for m in terms),flush=True)
    base=list(map(scope,rules))
    for scopes in (original,segments,list(terms)):
        seq,data=order(members,base+scopes)
        print('width rows pairs',data,flush=True)
    return members,rules,terms,seq

class Node:
    __slots__='all','poly','op','left','right','mask'
    def __init__(self,k,p,op,l,r,mask):
        self.all,self.poly,self.op,self.left,self.right,self.mask=k,p,op,l,r,mask

class Solver:
    def __init__(self):
        self.work=Counter()
        self.one=self.leaf(0)
    def node(self,k,p,op=0,l=None,r=None,mask=0):
        self.work['coeff']+=len(p)
        self.work['nodes']+=1
        assert self.work['coeff']<=300000 and k.bit_length()<=10000
        return Node(k,p,op,l,r,mask)
    def leaf(self,v,mask=0):
        return self.node(1,{v:1},mask=mask)
    def times(self,a,b):
        if not a or not b: return None
        if a is self.one: return b
        if b is self.one: return a
        self.work['pairs']+=len(a.poly)*len(b.poly)
        assert self.work['pairs']<=5000000
        top=min(a.poly)+min(b.poly)+32
        p=Counter()
        for i,x in a.poly.items():
            for j,y in b.poly.items():
                if i+j<=top: p[i+j]+=x*y
        return self.node(a.all*b.all,dict(p),1,a,b)
    def plus(self,a,b):
        if not a: return b
        if not b: return a
        top=min(min(a.poly),min(b.poly))+32
        p=Counter(a.poly)
        p.update(b.poly)
        return self.node(a.all+b.all,{k:v for k,v in p.items() if k<=top},2,a,b)
    def solve(self,members,rules,terms,seq):
        factors=[]
        for c in rules:
            mask=scope(c)
            fail=sum(idx(-x) for x in c if x<0)
            factors.append((mask,{fail:None}))
        for mask,v in terms.items(): factors.append((mask,{mask:self.leaf(v)}))
        pos={v:i for i,v in enumerate(seq)}
        bins=defaultdict(list)
        def put(m,t):
            first=min(bits(m),key=pos.get) if m else 0
            bins[first].append((m,t))
        for m,t in factors: put(m,t)
        for v in seq:
            fs=bins.pop(v,[])
            full=v
            for m,_ in fs: full|=m
            left=full^v
            self.work['rows']+=1<<full.bit_count()
            assert self.work['rows']<=100000
            yes=self.leaf(0,members[v])
            x=left
            table={}
            while True:
                a,b=self.one,yes
                for m,t in fs:
                    a=self.times(a,t.get(x&m,self.one))
                    b=self.times(b,t.get((x|v)&m,self.one))
                table[x]=self.plus(a,b)
                if not x: break
                x=(x-1)&left
            put(left,table)
        roots=[t[0] for _,t in bins[0]]
        if not roots: return self.one
        while len(roots)>1:
            roots=[self.times(x,y) for x,y in zip(roots[::2],roots[1::2])]+(roots[-1:] if len(roots)%2 else [])
        return roots[0]

def read(root,score,rank):
    mask=0
    todo=[(root,score,rank)]
    while todo:
        z,s,r=todo.pop()
        assert 0<=r<z.poly[s]
        a,b=z.left,z.right
        if z.op==0:
            mask|=z.mask
        elif z.op==2:
            cnt=a.poly.get(s,0)
            todo.append((a,s,r) if r<cnt else (b,s,r-cnt))
        else:
            for i in sorted(a.poly):
                n=b.poly.get(s-i,0)
                if r<a.poly[i]*n:
                    u,v=divmod(r,n)
                    todo.extend([(a,i,u),(b,s-i,v)])
                    break
                r-=a.poly[i]*n
            else: raise AssertionError
    return mask
