"""Cross-check controls, analytic counts and witnesses from both passes."""
import json
from pathlib import Path
from test_pivot import oracle
from math import comb
from pivot import pivotal
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent/"rank02"))
from test_rank import hidden

e=Path(__file__).resolve().parent
early,late=[list(map(json.loads,(e/f).read_text().splitlines()))
            for f in ('run.jsonl','refined.jsonl')]
assert len(early)==98 and len(late)==99
assert early[-1]==dict(name='cap',n=32,why='visits')
assert all(x['answer']==y['answer'] for x,y in zip(early[:-1],late))
for x in late:
    if x['name']=='hidden':
        n=x['n']
        for i,(cnt,mask) in enumerate(x['answer'],1):
            exact=int(i==1)
            for s in range(1,n):
                if i==s:
                    exact += comb(n-2,s-1)
                elif i==s+1:
                    exact += comb(n-2,s)
                else:
                    exact += 2*comb(n-3,s-1)
            assert cnt==exact
for n in range(1,9):
    blocks=hidden(n)
    assert oracle(n,blocks,n+1)==pivotal(n,blocks,n+1)[0]
print('exhaustive masks', sum(1<<x['n'] for x in late if 'prior' in x))
for k in ('untrimmed','separate','joint'):
    print(k,sum(x[k]['visits'] for x in early if 'prior' in x))
print('final',sum(x['joint']['visits'] for x in late if 'prior' in x))
