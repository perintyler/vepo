from pathlib import Path
from ast import literal_eval
from collections import Counter,defaultdict
here=Path(__file__).parent
charges=defaultdict(Counter)
z={}
totals=defaultdict(Counter)
def visits(w):return sum(w[k] for k in ['scan','index','forward','component'])
for l in (here/'nearest.log').read_text().splitlines():
    if not l.startswith('solution '):continue
    key,stats=l.split(' {')
    _,r,s,j,mode,bound,cost,ties=key.split()
    w=Counter(literal_eval('{'+stats))
    k=(r,s,j)
    charges[k][mode]=visits(w)
    totals[mode].update(w)
    z[k]=tuple(map(int,[bound,cost,ties]))
assess=Counter()
for k,v in charges.items():
    key='win' if v['reach']<v['direct'] else 'lose'
    assess[key]+=1
    print(k,key,v['reach'],v['direct'])
print('totals',sum(u>v for u,v,t in z.values()),[sum(col) for col in zip(*z.values())],assess)
for mode in totals:print(mode,visits(totals[mode]),dict(totals[mode]))
