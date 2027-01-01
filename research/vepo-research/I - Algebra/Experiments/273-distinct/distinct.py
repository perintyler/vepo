"""Count and select distinct minimizing routes through an exact cost machine."""
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class Optima:
    cost: int
    runs: int
    start: tuple
    stop: int
    arcs: dict
    counts: dict

    @property
    def size(self):
        return self.counts[self.start]

    def select(self,index):
        if type(index) is not int or not 0<=index<self.size:
            raise IndexError(index)
        here = self.start
        path = [here[0]]
        while here[0]!=self.stop:
            for nxt in self.arcs[here]:
                if index<self.counts[nxt]:
                    path.append(nxt[0])
                    here = nxt
                    break
                index -= self.counts[nxt]
        return tuple(path)


def distinct(machine,tolls=None,*,limit=100000):
    """Work backwards for tight transitions, forwards for subsets, backwards to merge."""
    start,end = machine.start,machine.stop
    out = defaultdict(list)
    for a,b in sorted(machine.matrices):
        out[a].append(b)
    costs,runs,tight = {},{},{}
    for a in sorted(machine.states,reverse=True):
        for i in range(len(machine.states[a])):
            if a==end:
                costs[a,i],runs[a,i] = 0,1
                continue
            steps = []
            for b in out[a]:
                add = 0 if tolls is None else tolls[a,b]
                for j,w in enumerate(machine.matrices[a,b][i]):
                    steps.append((w+add+costs[b,j],b,j))
            value = min(steps)[0]
            costs[a,i] = value
            tight[a,i] = [(b,j) for v,b,j in steps if v==value]
            runs[a,i] = sum(runs[b,j] for b,j in tight[a,i])

    live = defaultdict(set)
    live[start].add(1)
    transitions = {}
    for a in sorted(machine.states):
        for mask in sorted(live[a]):
            if len(transitions)>=limit:
                raise OverflowError("live subset limit")
            nxt = defaultdict(int)
            if a!=end:
                for i in range(mask.bit_length()):
                    if mask>>i&1:
                        for b,j in tight[a,i]:
                            nxt[b] |= 1<<j
            transitions[a,mask] = tuple(sorted(nxt.items()))
            for b,key in nxt.items():
                live[b].add(key)

    ids,arcs,counts = {},{},{}
    for a in sorted(live,reverse=True):
        classes = {}
        for mask in sorted(live[a]):
            row = tuple(ids[q] for q in transitions[a,mask])
            key = a,classes.setdefault(row,len(classes))
            ids[a,mask] = key
            arcs[key] = row
            counts[key] = sum(counts[q] for q in row) if row else 1
    return Optima(costs[start,0],runs[start,0],ids[start,1],end,arcs,counts)
