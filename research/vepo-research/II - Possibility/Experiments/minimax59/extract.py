from run import *
import json,math
d,W=plan(set(),set())
B={p:m&drop(keys)[p] for p,m in d.items()}
S=B.copy()
for p,b in keys: S[p]|=b
assert valid(S,boxes) and size(B)==16 and price(B,costs)==12243
rows=[]
for p in sorted(set(p for p,b in keys)):
    c=price({p:B[p]},costs)
    row=sorted((costs[p][b.bit_length()-1]-c,b) for b in bits(S[p]&~B[p]))
    assert min(row)[0]>=0
    rows.append([p,B[p].bit_count(),row])
assert math.prod(z for p,z,row in rows)==16
open('game.json','w').write(json.dumps([B,rows],sort_keys=True)+'\n')
