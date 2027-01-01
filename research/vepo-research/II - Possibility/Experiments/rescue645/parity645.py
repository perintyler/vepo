from source_space import *
from source_laws import Grounded
from rust_observations import reader
from visit_route import REFS
from line_edits import read_snapshot
from formula636 import formulas
from repair638 import guards
with reader() as binary:
    p=SourceSpace(*map(read_snapshot,REFS),binary)
    print("source",p.mapping,p.guards,p.discovery)
    inv=Grounded(p,binary)
    pair,V,C,E,D,M=list(formulas())[-1]
    assert pair==(16,0)
    assert set(V)==p.a.source|p.a.gates.keys()
    assert C+E==list(map(tuple,inv.clauses))
    assert D=={j:list(p.chunks[j][2:4]) for j in inv.older|inv.newer}
    assert guards()[pair]==p.guards
    print("match",len(V),len(C+E),len(D),len(p.guards))
