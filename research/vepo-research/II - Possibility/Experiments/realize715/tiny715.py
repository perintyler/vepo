from patch715 import *
import ast
from pathlib import Path
def obstruction(interaction):
    x=dict.fromkeys(range(1,7),False)
    B={(-5,1,2),(-6,1,2)}
    F=B|{(1,2),(-1,-2),(3,4),(-3,-4),(5,6),(-5,-6)}
    F|={(-1,-3,5),(-5,1),(-5,3)} if interaction=='and' else {(-1,5),(-3,5),(-5,1,3)}
    K=[(0,(i,TRUE),1) for i in range(1,5)]
    args=x,B,F,{},K
    groups,offset=pieces(args)
    assert [len(row) for row in groups]==[2,2] and offset==3
    w=Work()
    program=deviation(args,groups,offset,w)
    result=verify(args,groups,offset,program,w)
    assert result[0]==('violation' if interaction=='and' else 'overlap')
    print('obstruction',interaction,result)
    all_choices=0
    for a in [1,2]:
        for b in [3,4]:
            _,u,y,_=witness(*args,{a-1,b-1},3)
            assert u==x and y[5]==((a==1 and b==3) if interaction=='and' else (a==1 or b==3))
            all_choices+=1
    assert all_choices==4
for c in ['and','or']:obstruction(c)
counts=Counter()
rows=Path(__file__).with_name('main.log').read_text().splitlines()
assert len(rows)==26 and all("('ok'," in s for s in rows)
for s in rows:counts.update(ast.literal_eval(s[s.index("{"):]))
assert counts["solve"]<=512
print("totals",dict(counts))
