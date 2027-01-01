from itertools import chain
from hashlib import sha256
class Store:
    size=8
    def __init__(self,w):
        self.index={}
        self.w=w
    def key(self,row):
        out=[]
        self.w.charge('intern',len(row))
        for j in range(0,len(row),self.size):
            block=row[j:j+self.size]
            if block not in self.index:
                self.w.charge('blocks',1,400000)
                self.w.charge('cells',len(block),2000000)
                self.index[block]=block
            out.append(self.index[block])
        return tuple(out)
"""Best-first optimization of a product of ordered, edge-valued diagrams."""

from heapq import heappop, heappush

from migration_check import require


class Infeasible(ValueError):
    """No physical assignment satisfies all hard conditions."""


def bundle(diagram, edges, start):
    """Sum narrow factors to tighten the bound without expanding large joins."""
    supports = [0, 0]
    for k, lo, hi in diagram.nodes[2:]:
        bit = 1 << (k-start) if k >= start else 0
        supports.append(bit | supports[lo[0]] | supports[hi[0]])
    packets = []
    for edge in sorted(edges, key=lambda e: -supports[e[0]].bit_count()):
        mask = supports[edge[0]]
        diagram.work.charge("packet", len(packets))
        choices = [((s & mask).bit_count(), -(s | mask).bit_count(), -i)
                   for i, (s, _) in enumerate(packets) if (s | mask).bit_count() <= 8]
        if not mask or not choices:
            packets.append((mask, edge))
            continue
        i = -max(choices)[-1]
        s, previous = packets[i]
        combined = diagram.combine(previous, edge)
        if not combined[0]:
            raise Infeasible()
        packets[i] = s | mask, combined
    return [edge for _, edge in packets]


def search(nodes, edges, order, start, work):
    """Charge the gap to each factor's own maximum on every chosen edge."""
    if any(not t for t, _ in edges):
        raise Infeasible()
    potential = [None, 0]
    for _, lo, hi in nodes[2:]:
        potential.append(max(potential[t] + a for t, a in (lo, hi) if t))
    upper = sum(a + potential[t] for t, a in edges)
    roots = [t for t, _ in edges if t > 1]
    work["remaining"] = len(roots)
    store=Store(work)
    dist = {}
    queue = []

    forced=[(0,0),(0,0)]
    for k,(a,_),(b,_) in nodes[2:]:
        if k<start:
            forced.append((0,0))
            continue
        lo,hi=forced[a],forced[b]
        bit=1<<(k-start)
        if not a:forced.append((hi[0],hi[1]|bit))
        elif not b:forced.append((lo[0]|bit,lo[1]))
        else:forced.append((lo[0]&hi[0],lo[1]&hi[1]))
    support=[0,0]
    for k,(a,_),(b,_) in nodes[2:]:
        support.append((1<<(k-start))|support[a]|support[b] if k>=start else 0)

    memo={}
    def bound(t,off,on):
        off&=support[t]
        on&=support[t]
        if not (off|on):return potential[t],*forced[t]
        key=t,off,on
        if key in memo:return memo[key]
        work.charge('condition',1,400000)
        k,lo,hi=nodes[t]
        bit=1<<(k-start)
        best=None
        neg=pos=0
        for i,((child,add),exclude) in enumerate(((lo,on),(hi,off))):
            if child and not (exclude&bit):
                z,left,right=bound(child,off,on)
                if z is None:continue
                if i:right|=bit
                else:left|=bit
                if best is None:
                    neg,pos=left,right
                    best=z+add
                else:
                    neg&=left
                    pos&=right
                    best=max(best,z+add)
        memo[key]=(best,neg,pos)
        return memo[key]
    def push(items, cost, bits, previous=0):
        work.charge('probe',len(items))
        off=on=0
        for t in items:
            a,b=forced[t]
            off|=a
            on|=b
            if off&on:
                work['pruned']+=1
                return
        # Equal nodes can come from separate factors. Multiplicity matters.
        state = tuple(sorted(items, key=lambda t: (nodes[t][0], t)))
        row=state
        state=store.key(row)
        if state in dist and dist[state] <= cost:
            return
        while True:
            before=off,on
            advantage=0
            work.charge('round',len(items))
            for t in items:
                m,l,r=bound(t,off,on)
                off|=l
                on|=r
                if m is None or off&on:
                    work['local_conflict']+=1
                    return
                advantage+=potential[t]-m
            if before==(off,on):break
        require(advantage>=0 and cost+advantage>=previous)
        work.charge("push", 1, 200000)
        work.charge("cells",len(state),2000000)
        work.charge("flat",len(row))
        dist[state] = cost
        level = nodes[row[0]][0] if row else len(order)+1
        heappush(queue, (cost+advantage, -level, state, bits, cost))

    push(roots, 0, 0)
    while queue:
        prev, negative_level, state, bits, cost = heappop(queue)
        if dist[state] != cost:
            continue
        state=tuple(chain.from_iterable(state))
        if not state:
            x = {order[j-1]: bool(bits >> (j-start) & 1) for j in range(start, len(order)+1)}
            return upper-cost, x
        work.charge("expanded", 1)
        k = -negative_level
        require(start <= k <= len(order))
        for value in (0, 1):
            children = []
            loss = 0
            i = 0
            while i < len(state) and nodes[state[i]][0] == k:
                t = state[i]
                child, offset = nodes[t][value+1]
                if not child:
                    break
                loss += potential[t] - (offset + potential[child])
                if child > 1:
                    children.append(child)
                i += 1
            else:
                require(loss >= 0)
                work.charge("moves", len(state))
                children.extend(state[i:])
                push(children, cost+loss, bits | (value << (k-start)),prev)
    raise Infeasible()

