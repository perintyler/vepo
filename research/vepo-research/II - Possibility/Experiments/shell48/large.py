from real import triples,compile_family,direct
from count import *
from line_edits import _lines
from decoder import Decoder
import math
for name,a,b,t in triples():
    print(name,flush=True)
    f=compile_family(a,b)
    solver=Solver()
    try:
        root=solver.solve(*prepare(f,t))
    except (AssertionError,OverflowError) as error:
        print('limit or error',error,solver.work,flush=True)
        raise
    opt=min(root.poly)
    print('work',solver.work,flush=True)
    print('total',root.all,math.log2(root.all),flush=True)
    print('best',opt,'count',root.poly[opt],'within32',sum(root.poly.values()),flush=True)
    print('coeff',sorted(root.poly.items()),flush=True)
    assert opt=={'021':12243,'604':9541,'513':5862}[name]
    check=direct(a,b)
    decoder=Decoder(f)
    budget=Budget()
    for cost in sorted({opt,max(root.poly)}):
        for r in sorted({0,root.poly[cost]-1}):
            k=read(root,cost,r)
            files=f.materialize(k)
            assert decoder.decode(files)==k and check(files)
            assert cost==sum(distance(_lines(files.get(p,b'')),_lines(t.get(p,b'')),budget) for p in sorted(files.keys()|t.keys()))
            print('proof',cost,r,hex(k),flush=True)
    print('score',budget,flush=True)
