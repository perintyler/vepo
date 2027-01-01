"""Instrument edge iteration directly. Includes initial counting for both planners."""
from pathlib import Path
import sys,json
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r/'product'))
from exercise import factors
import partition as p
from queries import select
from frontier import layers

class Edges(tuple):
    visits=0
    def __iter__(self):
        for e in super().__iter__():
            Edges.visits+=1
            yield e

def traced(n,f):
    verdict,graph=layers(n,f)
    return verdict,tuple(map(Edges,graph))

def compare():
    out=[]
    p.layers=traced
    try:
        for copies in (1,16):
            n=8*copies
            f=factors(copies)+[((8*i+3,),'PF')for i in range(copies)]
            Edges.visits=0
            space=p.freeze(('base','v','env')+tuple(map(str,range(n))),n,f)
            setup=Edges.visits
            assert setup==sum(map(len,space.graph[1]))
            jobs=p.split(p.Cursor(space,0,space.count),4)
            def ranks(c):
                return range(c.next_rank,min(c.next_rank+12,c.stop))
            a=[select(space.graph,i) for c in jobs for i in ranks(c)]
            separate=Edges.visits
            Edges.visits=setup
            b=[]
            for c in jobs:
                for i in ranks(c):
                    mask,c=p.take(space,c)
                    b.append(mask)
            assert a==b and len(a)==len(set(a))
            assert separate==setup*(1+2*len(a)) and Edges.visits==setup*(1+len(a))
            out.append(dict(n=n,edges=setup,masks=len(a),separate=separate,shared=Edges.visits))
    finally:p.layers=layers
    return out
if __name__=='__main__':print(json.dumps(compare(),indent=2))
