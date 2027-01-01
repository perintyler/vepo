"""Witness retention experiments. IDs are indices into the size and reward vectors."""
from collections import Counter, deque
from functools import lru_cache
from itertools import permutations, product
import json

def submasks(mask):
    full = mask
    while True:
        yield mask
        if mask == 0:
            return
        mask = (mask-1) & full

assert set(submasks(7))==set(range(8))
assert set(submasks(5))=={0,1,4,5}

def normalize(rows):
    for row in rows:
        seen = []
        for x in row:
            if x in seen:
                yield tuple(seen)
                seen = []
            seen.append(x)
        yield tuple(seen)

class Trial:
    def __init__(self, sizes, rewards, entries, budget):
        self.sizes = sizes
        self.reward = rewards
        self.entries = entries
        self.budget = budget
        self.count = Counter()
        self.fits = [m.bit_count() <= entries and sum(v for i,v in enumerate(sizes) if m>>i&1) <= budget
                     for m in range(1<<len(sizes))]
        self.retained = [tuple(s for s in submasks(m) if self.fits[s]) for m in range(len(self.fits))]

    @lru_cache(None)
    def oracle(self, events):
        # Cache may drop any resident subset after each request, including the current item.
        if not events: return {0:0}
        x = events[-1]
        states = {}
        for mask, value in self.oracle(events[:-1]).items():
            value += self.reward[x] if mask>>x & 1 else 0
            for after in self.retained[mask | 1<<x]:
                self.count['dp_transitions'] += 1
                states[after] = max(states.get(after,-1),value)
        return states

    def simple(self, events):
        static = max(sum(self.reward[x]*max(events.count(x)-1,0) for x in range(len(self.sizes)) if m>>x&1)
                     for m in self.retained[-1])
        result = [static]
        for fifo in (False,True):
            q,mask,value = deque(),0,0
            for x in events:
                if mask>>x & 1:
                    value += self.reward[x]
                elif self.fits[1<<x]:
                    while fifo and not self.fits[mask|1<<x]:
                        mask ^= 1<<q.popleft()
                    if self.fits[mask|1<<x]:
                        mask |= 1<<x
                        q.append(x)
            result.append(value)
        return result

    def solve(self, rows):
        rows = tuple(normalize(rows))
        events = sum(rows,())
        rev = [i for i,row in enumerate(rows) for x in row]
        cuts = {p for p in range(len(events)-1) if rev[p]!=rev[p+1]}
        last, intervals = {}, []
        for p,x in enumerate(events):
            if x in last:
                intervals.append((last[x],p,x))
            last[x]=p
        exact = max(self.oracle(events).values())
        self.count['traces'] += 1
        self.count['events'] += len(events)
        self.count['intervals'] += len(intervals)
        def optimize(check):
            best, plan = -1,None
            for mask in range(1<<len(intervals)):
                self.count['subset_visits'] += 1
                score = sum(self.reward[x] for k,(_,_,x) in enumerate(intervals) if mask>>k&1)
                if score <= best: continue
                occ = [0]*len(events)
                for k,(a,b,x) in enumerate(intervals):
                    if mask>>k&1:
                        for p in range(a,b):
                            occ[p] |= 1<<x
                if all(self.fits[occ[p]] for p in check):
                    best,plan = score,(mask,occ)
            return best,plan
        relaxed,(mask,occ) = optimize(cuts)
        chosen = [edge for k,edge in enumerate(intervals) if mask>>k&1]
        # Source revision opens intervals, destination revision closes them.
        # Exhaustive directed cut for small examples.
        def cutscore(split):
            return sum(self.reward[x] for a,b,x in chosen if split[rev[a]]<=a and split[rev[b]]>=b)
        oriented = max(cutscore(split) for split in product((-1,len(events)),repeat=len(rows)))
        self.count['orientation_visits'] += 2**len(rows)
        assert 4*oriented>=relaxed and oriented<=exact<=relaxed,(oriented,exact,relaxed,chosen,cuts,events)
        adjacent = all(rev[b]==rev[a]+1 for a,b,_ in intervals)
        if adjacent:
            self.count['contiguous'] += 1
            assert 2*oriented>=relaxed
        if all(set(row)==set(rows[0]) for row in rows):
            assert exact==relaxed
        if all(s==self.sizes[0] for s in self.sizes):
            assert 2*exact>=relaxed
        self.count['strict'] += exact<relaxed
        self.count['half_equal_nonzero'] += 0<2*exact==relaxed
        rounds=0
        value=relaxed
        while True:
            bad={p for p,m in enumerate(occ) if not self.fits[m]}
            if not bad: break
            assert not bad & cuts
            rounds+=1
            cuts.update(bad)
            self.count['new_constraints']+=len(bad)
            value,(mask,occ)=optimize(cuts)
        assert value==exact
        self.count['refinements']+=rounds
        self.count['max_refinements']=max(self.count['max_refinements'],rounds)
        # One threshold per row, allowing an access to both close and open a chain.
        options=[tuple({-1,len(events),*(p for p,r in enumerate(rev) if r==i)}) for i in range(len(rows))]
        if oriented<exact:
            split=max(cutscore(t) for t in product(*options))
            n=1
            for opt in options: n*=len(opt)
            self.count['split_visits']+=n
        else: split=oriented
        assert oriented<=split<=exact
        self.count['split_improvement']+=split>oriented
        self.count['split_gap']+=split<exact
        self.count['split_below_half']+=2*split<relaxed
        static,first,fifo=self.simple(events)
        assert max(static,first,fifo)<=exact
        for name,x in zip(('static','first','fifo','exact','bound','directed','split'),(static,first,fifo,exact,relaxed,oriented,split)):
            self.count['profit_'+name]+=x
        # Replay exactly the selected residence sets, including cold acquisition of each occurrence.
        resident=0
        observed=[]
        hits=0
        for p,x in enumerate(events):
            if resident>>x&1: hits+=self.reward[x]
            assert not (occ[p] & ~(resident | 1<<x))
            observed.append((rev[p],p,x))
            resident=occ[p]
        assert hits==exact and observed==[(r,p,x) for p,(r,x) in enumerate(zip(rev,events))]
        self.certificate = tuple(occ)
        return dict(exact=exact,relaxed=relaxed,directed=oriented,split=split,static=static,first=first,fifo=fifo,rounds=rounds)

def main():
    fixtures=[
        ('five_cycle',((0,),(1,4,0),(2,1),(3,2,4),(3,)),(7,6,6,7,4),3,10,2,5),
        ('turnover',((0,),(1,0),(1,)),(1,1),1,1,1,2),
        ('restoration',((0,),(1,),(0,)),(1,1),1,1,1,1),
        ('scan',((0,1,2),)*4,(1,1,1),2,2,6,6),
        ('repeat',((0,0,1),(1,0)),(1,1),1,1,2,2),
        ('no_reuse',((0,1),(2,3)),(2,3,1,1),2,4,0,0)]
    for label,rows,sizes,count,budget,opt,relax in fixtures:
        t=Trial(sizes,(1,)*len(sizes),count,budget)
        answer=t.solve(rows)
        print(label,json.dumps(answer,sort_keys=True),flush=True)
        assert (answer['exact'],answer['relaxed'])==(opt,relax)
    universe=[row for k in range(4) for row in permutations(range(3),k)]
    for args in [((1,1,1),(1,1,1),1,1),((1,2,3),(1,4,2),2,3)]:
        t=Trial(*args)
        for rows in product(universe,repeat=4):
            t.solve(rows)
        print(args,json.dumps(t.count,sort_keys=True),flush=True)
        t.oracle.cache_clear()
if __name__=='__main__': main()
