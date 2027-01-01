from heapq import heappop,heappush
from collections import defaultdict
from residual_search import Infeasible

BITS=18
MASK=(1<<BITS)-1

class Factor:
    def __init__(self,nodes,root,w):
        seen=set()
        todo=[root]
        self.price={}
        self.root=root
        self.nodes=nodes
        self.w=w
        while todo:
            u=todo.pop()
            if u<2 or u in seen:continue
            w.charge('factor_nodes',1,400000)
            seen.add(u)
            k,lo,hi=nodes[u]
            self.price[k]=0
            todo.extend((lo[0],hi[0]))
        self.ids=sorted(seen)
    def values(self,key=None,bit=None):
        self.w.charge('backward',len(self.ids))
        scores={0:None,1:0}
        for u in self.ids:
            k,(l,x),(h,y)=self.nodes[u]
            left,right=scores[l],scores[h]
            if k==key:
                r,c=(right,y) if bit else (left,x)
                scores[u]=None if r is None else r+c
                continue
            v=self.price[k]
            if left is not None:left+=x+min(0,-v)
            if right is not None:right+=y+min(0,v)
            scores[u]=right if left is None else left if right is None else max(left,right)
        return scores
    def difference(self,k):
        a=self.values(k,0)[self.root]
        b=self.values(k,1)[self.root]
        if a is not None and b is not None:
            return b-a+self.price[k]

def prices(nodes,roots,start,n,w,sweeps):
    assert len(nodes)<=MASK
    factors=[Factor(nodes,u,w) for u in roots]
    buckets=defaultdict(list)
    for f in factors:
        for k in f.price:
            assert k>=start
            buckets[k].append(f)
    base=sum(f.values()[f.root] for f in factors)
    for turn in range(sweeps):
        for k in sorted(buckets,reverse=bool(turn%2)):
            if len(buckets[k])<2:continue
            changes=[]
            for f in buckets[k]:
                diff=f.difference(k)
                if diff is not None:changes.append((f,diff))
            if len(changes)<2:continue
            q,r=divmod(sum(d for f,d in changes),len(changes))
            for j,(f,d) in enumerate(changes):
                f.price[k]+=q+int(j<r)-d
            w.charge('average',1)
    bias=[0]*(n+2)
    for k in range(n,start-1,-1):
        assert sum(f.price[k] for f in buckets[k])==0
        bias[k]=bias[k+1]+sum(max(0,f.price[k]) for f in buckets[k])
    potential={}
    for j,f in enumerate(factors):
        values=f.values()
        for u in f.ids:potential[(j<<BITS)|u]=values[u]
    total=sum(potential[(i<<BITS)|t] for i,t in enumerate(roots))+bias[start]
    assert total<=base
    w['improvement']=base-total
    return potential,bias

def engine(sweeps):
    def search(nodes,edges,order,start,work):
        if any(not t for t,_ in edges):raise Infeasible()
        roots=[t for t,_ in edges if t>1]
        n=len(order)
        P,C=prices(nodes,roots,start,n,work,sweeps)
        original,unused=prices(nodes,roots,start,n,work,0)
        state=tuple((i<<BITS)|t for i,t in enumerate(roots))
        def level(a):return nodes[a&MASK][0]
        upper=sum(x for _,x in edges)+sum(P[a] for a in state)+C[start]
        queue=[]
        dist={}
        def push(items,bits,loss,prev):
            state=tuple(sorted(items,key=lambda a:(level(a),a)))
            k=level(state[0]) if state else n+1
            value=loss+C[prev]-C[k]
            assert value>=0
            if state in dist and dist[state]<=value:return
            work.charge('push',1,200000)
            work.charge('cells',len(state),2000000)
            dist[state]=value
            penalty=max(0,C[k]+sum(P[t]-original[t] for t in state))
            heappush(queue,(value+penalty,-k,state,bits,value))
        work['remaining']=len(state)
        push(state,0,0,start)
        while queue:
            priority,neg,state,bits,cost=heappop(queue)
            if dist[state]!=cost:continue
            if not state:
                return upper-cost,{order[j-1]:bool(bits>>(j-start)&1) for j in range(start,n+1)}
            k=-neg
            work.charge('expanded',1)
            for b in (0,1):
                loss=0
                items=[]
                i=0
                while i<len(state) and level(state[i])==k:
                    tag=state[i]
                    child,x=nodes[tag&MASK][1+b]
                    if not child:break
                    loss+=P[tag]-x
                    if child>1:
                        u=(tag&~MASK)|child
                        loss-=P[u]
                        items.append(u)
                    i+=1
                else:
                    work.charge('moves',len(state))
                    items.extend(state[i:])
                    after=level(min(items,key=level)) if items else n+1
                    assert loss+C[k]-C[after]>=0
                    push(items,bits|(b<<(k-start)),cost+loss,k)
        raise Infeasible()
    return search
