import ast
from inputs import *
import scalar,endpoint
n,r,e=source(sys.argv[1])
for row in reversed((here/'layout.txt').read_text().splitlines()):
    if row.startswith('layout file'):
        seq=ast.literal_eval(row[row.index('['):])
        for model in (scalar,endpoint):
            model.order=lambda g,m:[(i,0) for i in seq]
            print(row.split()[1],model.__name__)
            res=model.solve_reduced(n,r,e,'revfile')
            if res: print('hist',sorted(res.items()))
