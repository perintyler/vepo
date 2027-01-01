from pathlib import Path
from collections import Counter
import ast
out=Counter()
for s in Path(__file__).with_name('scope.log').read_text().splitlines():
    if s.startswith('case '):
        v,c=s.split(' {',1)
        n,digits,best,greedy,parts,batches,chosen=map(int,v.split()[-7:])
        out.update(n=n,best=best,greedy=greedy,better=int(best<greedy),parts=parts,batches=batches,chosen=chosen)
    if s.startswith('dp '):out['dp']+=1
print(dict(out),1-out['best']/out['greedy'])
