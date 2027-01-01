from collections import Counter
from math import prod
class Graph:
    def __init__(self):
        self.nodes=[('zero',()),('one',())]
        self.unique={}
        self.scope=[0,0]
        self.arcs=0
    def make(self,node,S):
        if node not in self.unique:
            cost=0 if node[0]=='lit' else len(node[1])
            if self.arcs+cost>2000000 or len(self.nodes)>=200000:raise OverflowError('circuit')
            self.arcs+=cost
            self.unique[node]=len(self.nodes)
            self.nodes.append(node)
            self.scope.append(S)
        return self.unique[node]
    def lit(self,j,b):
        return self.make(('lit',(j,b)),1<<j)
    def times(self,*args):
        if 0 in args:return 0
        args=tuple(sorted(i for i in args if i!=1))
        if not args:return 1
        if len(args)==1:return args[0]
        S=0
        for i in args:
            assert not S&self.scope[i]
            S|=self.scope[i]
        return self.make(('and',args),S)
    def plus(self,items):
        args=tuple(sorted(i for i in items if i))
        if not args:return 0
        if len(args)==1:return args[0]
        assert len(args)==len(set(args))
        S=self.scope[args[0]]
        assert all(self.scope[i]==S for i in args)
        return self.make(('or',args),S)
    def merge(self,table):
        return {k:self.plus(v) for k,v in table.items()}
    def rectangles(self,pairs):
        if len(pairs)==1:return self.times(*pairs[0])
        def groups(reverse):
            adj={}
            for a,b in pairs:
                if reverse:a,b=b,a
                adj.setdefault(a,[]).append(b)
            result={}
            for a,r in adj.items():
                result.setdefault(tuple(sorted(r)),[]).append(a)
            return result
        best=min([groups(False),groups(True)],key=lambda g:(len(g),sum(len(k)+len(v) for k,v in g.items())))
        return self.plus(self.times(self.plus(L),self.plus(R)) for R,L in best.items())
    def contract(self,table):
        return {k:self.rectangles(v) for k,v in table.items()}
    def report(self,root):
        count=[0,1]
        for op,args in self.nodes[2:]:
            if op=='lit':count.append(1)
            elif op=='and':count.append(prod(count[t] for t in args))
            elif op=='or':count.append(sum(count[t] for t in args))
        live={root}
        arcs=0
        for k in reversed(range(len(self.nodes))):
            if k in live:
                op,args=self.nodes[k]
                if op in ('and','or'):
                    live.update(args)
                    arcs+=len(args)
        print('live',len(live),arcs,Counter(self.nodes[i][0] for i in live),self.scope[root].bit_count())
        return count[root]
