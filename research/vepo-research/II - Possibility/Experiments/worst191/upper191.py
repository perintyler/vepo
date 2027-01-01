from conditional190 import *
from types import SimpleNamespace
import ast
def prior():
    for line in (Path(__file__).parent.parent/'conditional190'/'first.log').read_text().splitlines():
        t,c,p=line.split(maxsplit=2)
        v=max(x[0] for x in ast.literal_eval(p.split(']')[0]+']'))
        yield t,v
def run():
    for (t,v),(z,Q,A) in zip(prior(),kernels(),strict=True):
        assert t==z
        U={1<<i:r[1] for i,r in enumerate(A)}
        E={1<<i:r[0] for i,r in enumerate(A)}
        w=Work()
        class Upper(Tags):
            def __init__(self):
                self.E,self.Q,self.w=E,union(Q),w
                self.count=lambda m:m.bit_count()
        u,s,b=Upper().best(U)
        print(t,v,(v-1).bit_length(),u,s,dict(w))
if __name__=='__main__':run()
