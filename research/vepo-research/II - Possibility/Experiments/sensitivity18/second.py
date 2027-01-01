import ast,scalar,membership
from inputs import *
n,r,e=source(sys.argv[1])
row=next(x for x in (here/'layout.txt').read_text().splitlines() if x.startswith('layout file'))
seq=ast.literal_eval(row[row.index('['):])
for k in (4,7):
    other=[v for i in range(0,len(seq),k) for v in reversed(seq[i:i+k])]
    print(k,other)
    for module in (scalar,membership):
        module.order=lambda f,t:[(i,0) for i in other]
        print(module.__name__,module.solve_reduced(n,r,e,'revfile'))
