"""Causal proof of ancestor vacancy in all overlap-preserving schedules."""
from collections import defaultdict
from functools import lru_cache
from types import MappingProxyType

from elide import Program
from guards import prefixes


class CausalProgram(Program):
    def __init__(self,scripts,*,limit=2000000):
        super().__init__(scripts)
        self.baseline = self.capacity
        names = sorted({p for row in self.jobs.values() for p,_,_,_ in row})
        bits = {p:1<<i for i,p in enumerate(names)}
        below = defaultdict(int)
        for p in names:
            for a in prefixes(p):
                below[a] |= bits[p]
        masks = {e:sum(bits[p] for p,_,_,_ in row) for e,row in self.jobs.items()}
        incoming = defaultdict(list)
        past = defaultdict(int)
        for u,v in self.jobs:
            incoming[v].append(u)
            past[v] |= past[u]|masks[u,v]

        @lru_cache(maxsize=100000)
        def forced(v,live,region):
            nonlocal limit
            if not live or not region:
                return False
            for u in incoming[v]:
                limit -= 1
                if limit<0:
                    raise OverflowError("causal predecessor limit")
                z = masks[u,v]
                if z&live and z&region:
                    continue
                nxt = live|z if z&live else live
                if not forced(u,nxt&past[u],region&past[u]):
                    return False
            return True

        jobs,capacity = {},{}
        initial = limit
        for e,row in self.jobs.items():
            u,v = e
            compiled = []
            count = 0
            for p,old,new,guards in row:
                holes = []
                for key,ok in guards:
                    if not ok and key!=p:
                        ok = forced(u,masks[e]&past[u],below[key]&past[u])
                    holes.append((key,ok))
                    count += int(ok)
                compiled.append((p,old,new,tuple(holes)))
            jobs[e] = tuple(compiled)
            capacity[e] = count
        self.visits = initial-limit
        forced.cache_clear()
        self.jobs = MappingProxyType(jobs)
        self.capacity = MappingProxyType(capacity)
