from pathlib import Path
from collections import Counter
import json
home=Path(__file__).parent
def read(f):
    rows=[json.loads(l) for l in (home/(f+'.log')).read_text().splitlines()]
    assert len(rows)==26
    return rows
prior=list(map(read,['../panel795/new','../ablate796/plain','../ablate796/large']))
total=[Counter() for _ in range(3)]
choices=[Counter(),Counter()]
extra=Counter()
for i,(name,d,tests) in enumerate(read('scope')):
    points=[]
    for p,(pred,w,g) in enumerate(tests):
        row=prior[p][i]
        assert row['name']==name and row['d']==d
        a=row['arithmetic']
        b=row['reverse']
        assert pred==[a['pairs'],b.get('block',0),b['outside'],a['coefficients']]
        points.append((sum(pred[:2]),pred[2],pred[3],p))
        extra.update(runs=w['runs'],nodes=w['live'],factoring=g['terms'],joins=g['join'])
    constrained=min(q for q in points if all(q[j]<=points[0][j] for j in (1,2)))
    winner=min(points)
    choices[0][winner[3]]+=1
    choices[1][constrained[3]]+=1
    for c,(ops,r,s,p) in zip(total,[points[0],winner,constrained]):
        c.update(trials=ops,states=r,coeff=s)
    print(name,d,points[0][0],winner[0],winner[-1],constrained[0],constrained[-1])
print('extra',dict(extra))
print('selected',list(map(dict,choices)))
print('totals',list(map(dict,total)))
