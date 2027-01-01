from run import *
import json,itertools
B,rows=json.load(open('game.json'))
assert valid(B,boxes) and price(B,costs)==12243
open('public.json','w').write(json.dumps([dom,boxes,costs,order],sort_keys=True)+'\n')
targets=[]
for p,free,ops in rows:
    if free==1 and 2<=sum(c==1 for c,k in ops)<=5: targets.append((p,ops[0][1]))
print('targets',targets)
for hit in [(targets[0],)]+list(itertools.combinations(targets,2))[:10]:
    print('hit',hit)
    d,proposal=plan(set(),set(hit))
    print('volume',size(d))
