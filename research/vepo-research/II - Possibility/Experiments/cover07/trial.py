import sys,json
from pathlib import Path
from test_cover import check,tiny,encode
from cover import keys,project,solve
sys.path.append(str(Path(__file__).resolve().parent.parent/'cut01'))
from test_interval import real

for case in tiny():
    print(json.dumps(check(*case)))
print(json.dumps(check(*encode([{0,1,2,3},{0,1,4},{2,3,5}],6))))
blocks=[(i,z.splitlines(True),o.splitlines(True)) for i,(z,o) in enumerate(real())]
for ranks in ([231],[408],[482],[231,408,482]):
    print(json.dumps(check(12,blocks,ranks)))
n=96
for name,blocks,r in [
    ('rare',[(i,'','a') for i in range(n)],95),
    ('parity',[(i,'','a') for i in range(n)]+[(0,'ab'*49,'ab'*49)],97)]:
    ids,profiles,work=project(n,blocks,[r])
    radius=next(j for j in range(n) if solve(ids,profiles,j)[0]!=None)
    wins=solve(ids,profiles,radius)[0]
    assert set(ids)<=set().union(*(keys(blocks,[r],x) for x in wins))
    print(json.dumps(dict(name=name,radius=radius,wins=wins,work=work)))
