"""Online exact samples and static epoch comparisons, Python 3.13.12."""
from pathlib import Path
from collections import Counter
import sys,json,random
root=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(root/'guard26'),str(root/'atlas24')]
from guard import Forest
import atlas

def comb(r):
    g=8*r; b=(r**3-1).bit_length();n=11*r+b
    path=();parts={};threats=set()
    for i in range(r):
        s=2*i;x=s+1
        parts[path+((s,0),(x,1))]=1
        side=path+((s,1),)
        for j in range(2*r,2*r+g):
            for z in (0,1):parts[side+((j,1),(x,z))]=2
            side+=((j,0),)
        parts[side]=3;threats.add(side)
        path+=((s,0),(x,0))
    for j in range(10*r,11*r):
        parts[path+((j,1),)]=4
        path+=((j,0),)
    for z in range(1<<b):
        parts[path+tuple((11*r+i,(z>>i)&1) for i in range(b))]=5
    assert sum(1<<(n-len(p)) for p in parts)==1<<n
    return n,parts,threats
def fastoracle(parts):
    root={}
    for c,label in parts.items():
        t=root
        for j,b in c:
            assert t.setdefault('j',j)==j
            t=t.setdefault(b,{})
        assert not t
        t['result']=(c,label)
    def query(z):
        t=root
        while 'j' in t:t=t[(z>>t['j'])&1]
        return t['result']
    return query

# rows are (support, positive literals) bitsets, permuted by priority.
# Store references only once at the leaves and collect on rebuilding.
class Tree:
    def __init__(self,n,rng,w):
        self.w=w;self.order=list(range(n));rng.shuffle(self.order)
        self.pos={j:1<<i for i,j in enumerate(self.order)}
        self.universe=(1<<n)-1
        self.t=None
    def row(self,c):
        return sum(self.pos[j] for j,b in c),sum(self.pos[j] for j,b in c if b)
    def build(self,rows,free):
        if not rows:return None
        self.w['build_nodes']+=1
        common=free
        for s,x in rows:common&=s
        self.w['build_and']+=len(rows)
        if not common:
            assert len(rows)==1 and not rows[0][0]&free
            return [0,0,rows[0]]
        bit=common&-common
        sides=[[],[]]
        for row in rows:sides[int(bool(row[1]&bit))].append(row)
        self.w['build_split']+=len(rows)
        children=[self.build(side,free^bit) for side in sides]
        self.w['mass_add']+=1
        return [bit,sum(k[1] if k else 1<<(free.bit_count()-1) for k in children),*children]
    def rows(self,t):
        if not t:return
        if not t[0]:yield t[2];return
        yield from self.rows(t[2]);yield from self.rows(t[3])
    def put(self,row,t,free):
        self.w['put']+=1
        if t is None:return self.build([row],free)
        bit=t[0];assert bit
        if not bit&row[0]:
            rows=list(self.rows(t))
            self.w['loss']+=1
            self.w['loss_rows']+=len(rows)
            self.w['loss_literals']+=sum((s&free).bit_count() for s,x in rows)
            return self.build(rows+[row],free)
        i=2+int(bool(row[1]&bit))
        t[i]=self.put(row,t[i],free^bit)
        t[1]-=1<<(len(self.order)-row[0].bit_count())
        self.w['mass_sub']+=1
        return t
    def select(self,rank):
        t=self.t;free=self.universe;z=0
        while t is not None:
            bit=t[0];assert bit and rank<t[1]
            free^=bit
            self.w['rank_step']+=1
            size=t[2][1] if t[2] else 1<<free.bit_count()
            side=int(rank>=size)
            if side:z|=bit;rank-=size
            t=t[2+side]
        assert rank<1<<free.bit_count()
        while free:
            bit=free&-free;free^=bit
            if rank&1:z|=bit
            rank>>=1
        return sum(1<<j for i,j in enumerate(self.order) if z>>i&1)

def search(n,oracle,seed,epoch,tiny,threats):
    rng=random.Random(seed)
    w=Counter();tree=Tree(n,random.Random(seed+100000),w)
    mass=cap=1<<n;known={};recent=Forest(w)
    while mass:
        if epoch and 2*mass<=cap:
            rows=[tree.row(c) for c in known]
            w['snapshot_literals']+=sum(len(c) for c in known)
            w['snapshots']+=1
            tree.t=tree.build(rows,tree.universe)
            recent=Forest(w);cap=mass
        size=cap if epoch else mass
        assert size==(tree.t[1] if tree.t else 1<<n)
        if tiny and not epoch:
            all_x={tree.select(i) for i in range(mass)}
            assert len(all_x)==mass and all(not any(atlas.accepts(c,x) for c in known) for x in all_x)
        z=tree.select(rng.randrange(size));w['draws']+=1
        if epoch and recent.lookup([(z>>j)&1 for j in range(n)]) is not None:
            w['reject']+=1;continue
        c,label=oracle(z)
        assert c not in known and atlas.accepts(c,z)
        known[c]=label
        w['calls']+=1;w['returned']+=len(c);mass-=1<<(n-len(c))
        if epoch:recent.add(c)
        else:
            old=w['loss_literals']
            tree.t=tree.put(tree.row(c),tree.t,tree.universe)
            if c in threats:
                w['threat_literals']+=w['loss_literals']-old
                w['threat_losses']+=int(w['loss_literals']>old)
        assert mass>=0
    return known,w
def main():
    seed=291219;rng=random.Random(seed);totals=[Counter() for _ in range(4)]
    def case(n,parts,seed,r=0,threats=()):
        oracle=fastoracle(parts)
        ordered,wo=atlas.scheduled(n,oracle);assert ordered==parts
        if not r:
            cond,wc=atlas.discover(n,oracle,seed,'conditional');assert cond==parts
            totals[2].update(wo);totals[3].update(wc)
        arms=[]
        for epoch in [False,True]:
            actual,w=search(n,oracle,seed,epoch,not r,threats)
            assert actual==parts
            arms.append(w)
            if not r:totals[int(epoch)].update(w)
        if r:print(json.dumps([r,n,len(parts),wo,*arms]),flush=True)
    for i in range(240):
        n=rng.randint(1,7)
        case(n,atlas.random_tree(rng,n,n),seed+i)
    print(json.dumps(totals),flush=True)
    for r in [2,3,4,6,8,10]:
        n,parts,threats=comb(r)
        case(n,parts,seed+r,r,threats)
if __name__=='__main__':main()
