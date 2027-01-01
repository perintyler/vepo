from pathlib import Path
from collections import Counter
import ast
s=Counter()
for line in Path(__file__).with_name('first.txt').read_text().splitlines():
    if not line.startswith('cover '):continue
    pre,z=line.split(' {')
    _,i,m=pre.split()[:3]
    n,N=map(int,pre.split()[-2:])
    if i=='wide':continue
    s.update(ast.literal_eval('{'+z))
    s.update(weights=int(m)+1,covered=n,fall=N-n)
print(dict(s))
