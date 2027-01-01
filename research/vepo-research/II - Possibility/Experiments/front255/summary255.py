from pathlib import Path
import ast
from collections import Counter
root=Path(__file__).parent
def read(i):return ast.literal_eval((root/f'{i}.log').read_text().splitlines()[0][7:])
C=read(0)
assert C==read(1)
T=Counter()
for line in (root.parent/'histogram251'/'main.log').read_text().splitlines()[:2]:
    T.update(ast.literal_eval(line[line.index('{'):line.index(' Work')]))
for _ in range(2):T.update(C)
N=32462274099462807291494400
assert sum(T.values())==N*(N-1)
for name,c in [('cross',C),('total',T)]:
    n=sum(c.values())
    print(name,n,'mean',sum(i*z for i,z in c.items())/n)
    print('exact',sorted(c.items()))
    print('tail',[(i,sum(z for j,z in c.items()if j>=i)/n)for i in sorted(c)])
