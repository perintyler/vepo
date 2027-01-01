from collections import Counter
from order_blocks import Work
from lift_front import add,ZERO
from migration_check import require
from image_front import signed,ImageFront
from repair_rules import labels

def sub(a,b):
    return tuple(i-j for i,j in zip(a,b,strict=True))

class Query:
    def __init__(self,z,root,chunks,prepaid=()):
        self.z,self.chunks=z,chunks
        self.w=Work()
        bits={p:1<<i for i,p in enumerate(sorted({p for p,t,n in chunks}))}
        require(set(prepaid)<=bits.keys())
        self.bit=[bits[p] for p,t,n in chunks]
        self.live=[0,0]
        for i,l,h in z.nodes[2:]:
            self.live.append(self.bit[z.order[i]]|self.live[l[0]]|self.live[h[0]])
        self.root=root[0],sum(bits[p] for p in set(prepaid))&self.live[root[0]]
        self.extra=(0,0,root[1])
        self.memo={}
        self.counts={add(c,self.extra):n for c,n in self.solve(self.root).items()}

    def arcs(self,key):
        node,paid=key
        i,l,h=self.z.nodes[node]
        j=self.z.order[i]
        bit=self.bit[j]
        if l[0]:
            yield None,(l[0],paid&self.live[l[0]]),(0,0,l[1])
        yield j,(h[0],(paid|bit)&self.live[h[0]]),(int(not paid&bit),self.chunks[j][2],h[1])

    def solve(self,key,depth=0):
        if depth>400:raise OverflowError('price depth')
        if key[0]==0:return {}
        if key[0]==1:return {ZERO:1}
        if key not in self.memo:
            self.w.charge('states',1,150000)
            prices=Counter()
            for j,target,fee in self.arcs(key):
                tails=self.solve(target,depth+1)
                self.w.charge('extensions',len(tails),2000000)
                for c,n in tails.items():prices[add(c,fee)]+=n
            self.w.charge('pareto',len(prices)**2)
            self.memo[key]={c:n for c,n in prices.items()
                            if not any(t!=c and all(x<=y for x,y in zip(t,c)) for t in prices)}
        return self.memo[key]

    def blocks(self,key,c):
        for j,target,fee in self.arcs(key):
            remaining=sub(c,fee)
            n=self.solve(target).get(remaining,0)
            if n:yield j,target,remaining,n

    def select(self,c,k):
        require(type(k) is int and 0<=k<self.counts.get(c,0))
        key=self.root
        rem=sub(c,self.extra)
        delta=set()
        while key[0]!=1:
            for j,target,next_cost,n in self.blocks(key,rem):
                if k>=n:
                    k-=n
                    continue
                if j is not None:delta.add(j)
                key,rem=target,next_cost
                break
            else:raise ValueError('empty block')
        require(k==0 and rem==ZERO)
        return frozenset(delta)

    def rank(self,c,delta):
        require(c in self.counts)
        key=self.root
        rem=sub(c,self.extra)
        k=0
        pending=set(delta)
        while key[0]!=1:
            i=self.z.order[self.z.nodes[key[0]][0]]
            for j,target,next_cost,n in self.blocks(key,rem):
                if (j is not None)!=(i in pending):
                    k+=n
                    continue
                pending.discard(i)
                key,rem=target,next_cost
                break
            else:raise ValueError('outside frontier')
        require(not pending and rem==ZERO)
        return k

def witness(x,B,F,D,K,delta,c):
    obs={i:q for i,(p,q,n) in enumerate(K)}
    pin=signed(obs,labels(x,obs)^delta)
    direct=ImageFront(x,B,set(F)|pin,D,K)
    actual=(len({K[i][0] for i in delta}),sum(K[i][2] for i in delta),c[2])
    require(set(direct.plans)=={actual})
    change,u,y=direct.witness(actual)
    require(change==delta)
    return actual,u,y,direct.work
