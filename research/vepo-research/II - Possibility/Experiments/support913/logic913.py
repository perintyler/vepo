from collections import Counter,defaultdict
from attached_rules import TRUE
from effect_spectrum import Budget
from call_paths import graph,matches
from itertools import chain

class Paths:
    def __init__(self,declarations,links,w):
        self.w=w
        self.facts=defaultdict(list)
        self.edges=defaultdict(list)
        for i,p,name,sig in declarations:self.facts[p,name].append((i,sig))
        for i,dst,alias,p,name in links:
            assert (alias=='*')==(name=='*')
            self.edges[dst,alias].append((i,p,name))

    def origins(self,p,name,sig,available):
        result={}
        queue=[(p,name,0)]
        seen=set()
        for path,alias,d in queue:
            if (path,alias) in seen:continue
            seen.add((path,alias))
            self.w.charge('slots',1)
            for i,s in self.facts.get((path,alias),()):
                self.w.charge('facts',1)
                if i in available and matches(s,sig):
                    result.setdefault((i,path,alias,s),d)
            for edge in [alias,'*']:
                for i,src,v in self.edges.get((path,edge),()):
                    self.w.charge('edges',1)
                    if i in available:queue.append((src,v if edge!='*' else alias,d+1))
        return result

class Entails:
    """Search for a partial blocker of every proof, with local conflict cuts."""
    def __init__(self,hard,flags,w):
        self.w=w
        self.flags=flags
        self.rows=defaultdict(list)
        self.assume={TRUE}
        for row in hard:
            w.charge('input',len(row),2000000)
            assert row
            c=frozenset(-i for i in row)
            self.rows[min(c)].append(c)

    def refute(self,off,sets,d):
        w=self.w
        if d>100:raise OverflowError('depth')
        w.charge('nodes',1,2000000)
        w['depth']=max(w['depth'],d)
        for lit in sorted(off):
            if -lit in off:
                w['contradictions']+=1
                return True
            for c in self.rows.get(lit,()):
                w.charge('literals',len(c))
                if c<=off:
                    w['hits']+=1
                    return True
        need=None
        for group in sets:
            w.charge('checks',len(group)+1)
            if any(-i in off for i in group):continue
            terms=group-off
            if not terms:
                w['complete']+=1
                return True
            if need is None or len(terms)<len(need):need=terms
        if need is None:return False
        for t in sorted(need):
            w.charge('copy',len(off)+1)
            if not self.refute(off|{-t},sets,d+1):return False
        return True

    def check(self,j,proofs):
        clauses=[]
        for ids in proofs:
            self.w.charge('terms',len(ids),2000000)
            clauses.append(set(chain.from_iterable(self.flags[i] for i in ids))-{TRUE})
        return self.refute(self.assume|set(self.flags[j]),clauses,0)

def controls():
    sig=('name',)
    links=[(0,'a','x','b','y'),(1,'b','y','a','x')]
    w=Budget()
    assert not Paths([],links,w).origins('a','x',sig,{0,1})
    assert set(Paths([(2,'b','y',sig)],links,w).origins('a','x',sig,{0,1,2}).values())=={1}
    p=Paths([(1,'a','X',sig),(2,'b','X',sig)],[(0,'c','*','a','*'),(0,'c','*','b','*')],w)
    assert len(p.origins('c','X',sig,{0,1,2}))==2
    flags=[(1,TRUE),(2,3),(2,4)]
    assert Entails([(-1,2),(-1,3,4)],flags,w).check(0,[[1],[2]])
    assert not Entails([(-1,3,4)],flags,w).check(0,[[1],[2]])
    assert not Entails([(-1,2)],flags,w).check(0,[[1],[2]])
    # Choose a blocker in each disjoint two-literal proof, reject only at leaves.
    from itertools import product
    flags=[(TRUE,TRUE)]+[(2*i+1,2*i+2) for i in range(10)]
    work=Budget()
    assert Entails(list(product(*flags[1:])),flags,work).check(0,[[i] for i in range(1,11)])
    assert work['hits']==1024
    return dict(small=w,wide=work)
