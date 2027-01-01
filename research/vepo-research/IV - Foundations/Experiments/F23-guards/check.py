from collections import Counter
from itertools import combinations, product
from math import comb
from random import Random

from guards import Histories, any_edge, select

if not __debug__: raise RuntimeError
used=Counter(reserved=15000)


def charge(key,n=1):
    if used.total()+n>175000: raise RuntimeError("cap")
    used[key]+=n


def batch():
    for s in ("aaaa","abab","ababa","aaaab","abcab"):
        n=len(s)
        all_edges=list(combinations(range(n),2))
        for m in range(n+1):
            embeddings={}
            for indices in combinations(range(n),m):
                charge("word")
                t="".join(s[i] for i in indices)
                embeddings.setdefault(t,{})[indices]=set(zip(indices,indices[1:]))
            for t,paths in embeddings.items():
                # Fixed deterministic subset of tests on longer strings.
                tests=[(),tuple(all_edges)]
                tests.extend((e,) for e in all_edges)
                tests.extend(list(combinations(all_edges,2))[::6 if n==5 else 1])
                for guards in tests:
                    cells=(n+1)*(m+1)
                    charge("dp",3*cells)
                    h=Histories(s,t,guards)
                    charge("embedding",len(paths)+h.count)
                    assert set(h.unrank(i) for i in range(h.count))=={
                        p for p,edges in paths.items() if set(guards)<=edges}
                    assert any_edge(s,t,guards)==sum(bool(set(guards)&e) for e in paths.values())
    print("prefix tables",used.total())


class Instance:
    def __init__(self):
        self.s=[]
        self.t=[]
        self.candidates=[]

    def block(self,q):
        # All tokens unique across blocks. Sentinels occur once.
        start=len(self.s)
        ids=list(range(start+1,start+q+1))
        self.s.extend([start,*ids,*ids,start+2*q+1])
        self.t.extend([start,*ids,start+2*q+1])
        return start

    def variable(self,degree):
        q=2*degree+2
        i=self.block(q)
        self.candidates.append(((i,i+1),(i+2*q,i+2*q+1)))
        return [((j,j+1),(j+q,j+q+1)) for j in range(i+2,i+2+2*degree,2)]

    def clause(self,ports):
        i=self.block(2)
        for selector,port in zip([(i,i+3),(i+1,i+4),(i+2,i+5)],ports,strict=True):
            self.candidates.append((selector,port))

    def uncovered(self):
        s,t=self.s,self.t
        assert max(s.count(c) for c in t)<=2
        ends=[x for candidate in self.candidates for g in candidate for x in g]
        assert len(ends)==len(set(ends))
        charge("gadget-dp",(len(s)+1)*(len(t)+1))
        h=Histories(s,t)
        hits=0
        for i in range(h.count):
            charge("gadget-history")
            path=h.unrank(i)
            assert [s[v] for v in path]==t
            seen=set(zip(path,path[1:]))
            hits+=any(a in seen and b in seen for a,b in self.candidates)
        return h.count-hits


def reductions():
    for code in range(8):
        edges=[e for i,e in enumerate(combinations(range(3),2)) if code>>i&1]
        g=Instance()
        ports=[g.variable(sum(i in e for e in edges)) for i in range(3)]
        for i,j in edges:
            g.candidates.append((ports[i].pop()[1],ports[j].pop()[1]))
        charge("graph",8)
        count=sum(not any(x[i] and x[j] for i,j in edges) for x in product([0,1],repeat=3))
        assert g.uncovered()==count
    print("all labelled simple graphs n=3")
    # A positive literal fails on the first copy, a negative on the second.
    for formula in [[(1,1,1)],[(1,1,1),(-1,-1,-1)],[(1,-2,1),(-1,2,2)],
                    [(1,2,-3),(-1,2,3)]]:
        g=Instance()
        n=max(abs(z) for c in formula for z in c)
        ports={i:g.variable(sum(abs(z)==i for c in formula for z in c)) for i in range(1,n+1)}
        for clause in formula:
            g.clause([ports[abs(z)].pop()[int(z<0)] for z in clause])
        charge("truth",2**n)
        exact=0
        for x in product([False,True],repeat=n):
            count=1
            for c in formula:
                count*=sum(x[abs(z)-1]==(z>0) for z in c)
            exact+=count
        result=g.uncovered()
        print(formula,result,exact)
        assert result==exact
    print("reductions",used.total())


def sample():
    # Rare event, two overlapping candidates and a disjoint alternative.
    s="a"*64
    t="a"*32
    # Use longer runs of obligatory consecutive selected positions.
    candidates=[list(zip(range(i,i+31),range(i+1,i+32))) for i in (0,0,32)]
    charge("sample-dp",4*65*33)
    charge("draw",3*32)
    charge("comparison",3*32*3+6*3)
    out=select(s,t,candidates,2,32,Random(23))
    assert (out.population,out.choices,out.support,out.estimated_hits)==(comb(64,32),(0,2),(1,1,1),2)
    print("rare",out)
    events=[[(0,1)],[(3,4)],[(1,2)],[(1,3),(3,4)]]
    charge("sample-dp",5*6*4)
    charge("draw",4*100)
    charge("comparison",4*100*4+8*16)
    out=select("aaaaa","aaa",events,2,100,Random(71))
    print("overlap",out)
    assert out.support==(3,3,3,1)


batch()
reductions()
sample()
print(used,used.total())

