from reuse705 import *
cases=[json.loads(l[5:]) for l in Path(__file__).with_name('main.log').read_text().splitlines() if l.startswith('case ')]
assert len(cases)==24
print('support',Counter(l[5][0] for l in cases),max(l[4][0] for l in cases))
S=[Counter() for i in range(6)]
cmp=Counter()
for p,j,n,ds,ix,s,d,a,ph in cases:
    for t,u in zip(S,[d,a,*ph[0],*ph[1]]):t.update(u)
    l=ph[0][0].get('pareto',0)
    r=a.get('nontrivial',0)+ph[0][1].get('pareto',0)
    cmp[(l>r)-(l<r)]+=1
    print('pair',p,j,ds,ix,s[:2],l,r)
print('cmp',dict(cmp))
for t in S:print(dict(t))
