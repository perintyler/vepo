from joint_profile import *
from spelling_cost import Work
import ast
from pathlib import Path
paths,pairs,stable,values=recover()
w=Work()
base,gains,roots=analyze(pairs,stable,values,w)
print(base,dict(w))
log=Path(__file__).parent.parent/'pool507'/'main.log'
target={int(s.split()[1]):dict(ast.literal_eval(s.split(' ',2)[2])) for s in log.read_text().splitlines() if s.startswith('row ')}
actual={n:{j:v for j,v in enumerate(r) if v} for n,r in gains.items() if max(r)}
assert target==actual and base==Fraction(235302427,1024)
print(len(gains),len(actual),sum(map(len,actual.values())))
