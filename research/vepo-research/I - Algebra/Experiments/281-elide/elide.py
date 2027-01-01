"""Elide proven guards on exact snapshot diffs under overlap-preserving schedules."""
from types import MappingProxyType

from git_replay import Index
from guards import Leaf,_valid,prefixes


class Program:
    def __init__(self,scripts):
        scripts = {e:tuple(row) for e,row in scripts.items()}
        names = {p for row in scripts.values() for p,old,new in row}
        for p in names:
            _valid(p)
            if any(a in names for a in prefixes(p)):
                raise ValueError("comparable file names")
        trees = {-1:{}}
        touched = {-1:set()}
        jobs,capacity = {},{}
        for e in sorted(scripts,key=lambda edge:edge[::-1]):
            u,v = e
            if u not in trees or not -1<=u<v:
                raise ValueError("unreachable job")
            tree = trees[u].copy()
            row = []
            known,seen = set(),set()
            count = 0
            for p,old,new in scripts[e]:
                if (p in seen or tree.get(p)!=old or old==new or
                        any(x is not None and not isinstance(x,Leaf) for x in (old,new))):
                    raise ValueError("inexact script")
                guards = [(p,p in touched[u])]
                if old is None:
                    guards.extend((a,p in touched[u] or a in known) for a in prefixes(p))
                if new is None:
                    del tree[p]
                else:
                    tree[p] = new
                seen.add(p)
                known.update(prefixes(p))
                count += sum(ok for _,ok in guards)
                row.append((p,old,new,tuple(guards)))
            if v in trees and trees[v]!=tree:
                raise ValueError("inconsistent join")
            trees[v] = tree
            support = touched[u]|seen
            touched[v] = touched[v]&support if v in touched else support
            jobs[e],capacity[e] = tuple(row),count
        self.jobs = MappingProxyType(jobs)
        self.capacity = MappingProxyType(capacity)

    def bind(self,grants):
        if not grants.keys()<=self.jobs.keys():
            raise ValueError("unknown grant")
        jobs = {}
        for e,row in self.jobs.items():
            budget = grants.get(e,0)
            if type(budget) is not int or not 0<=budget<=self.capacity[e]:
                raise ValueError("invalid grant")
            compiled = []
            for p,old,new,guards in row:
                checks = []
                for key,optional in guards:
                    if budget and optional:
                        budget -= 1
                    else:
                        checks.append(key)
                compiled.append((p,old,new,tuple(checks)))
            jobs[e] = tuple(compiled)
        return Runner(MappingProxyType(jobs))

    def execute(self,host,path,grants,order=None):
        return self.bind(grants).execute(host,path,order)


class Runner:
    """Use the table created by Program.bind for one or more routes."""
    def __init__(self,jobs):
        self.jobs = jobs

    def execute(self,host,path,order=None):
        """Return tree or failure plus measured index operations, excluding setup."""
        if not path or path[0]!=-1:
            raise ValueError("route must start at empty snapshot")
        edges = tuple(zip(path,path[1:]))
        order = edges if order is None else tuple(order)
        if (len(order)!=len(edges) or set(order)!=set(edges)
                or any(e not in self.jobs for e in edges)):
            raise ValueError("invalid schedule")
        pos = {e:i for i,e in enumerate(order)}
        last = {}
        for e in edges:
            for p,_,_,_ in self.jobs[e]:
                if pos[e]<=last.get(p,-1):
                    raise ValueError("schedule reverses conflicting jobs")
                last[p] = pos[e]
        idx = Index()
        for p,x in host.items():
            _valid(p)
            if not isinstance(x,Leaf) or any(a in host for a in prefixes(p)):
                raise ValueError("invalid host tree")
            idx.change(p,x)
        idx.work.clear()
        for e in order:
            for p,old,new,guards in self.jobs[e]:
                for key in guards:
                    if old is not None:
                        ok = idx.leaf(p)==old
                    elif key==p:
                        ok = idx.check(idx.counts[p]==0)
                    else:
                        ok = idx.check(key not in idx.files)
                    if not ok:
                        return None,idx.work
                idx.change(p,new)
        return idx.files,idx.work
