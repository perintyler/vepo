from barriers import synthesize
from git_replay import snapshot,TIP
from guards import Leaf,apply
seen=set()
files=[]
for p,v in sorted(snapshot(TIP).items()):
    if p.startswith(b'crates/') and p.count(b'/')>=2 and v not in seen:
        files.append((p.split(b'/')[1],p.rsplit(b'.',1)[-1],v))
        seen.add(v)
modules=sorted({m for m,e,v in files})
roots=modules[:13]
n=len(roots)
tokens=[Leaf(0o100644,b'carrier'+m) for m in roots]
arcs=[]
for m,e,v in files:
    a=min(modules.index(m),n-1)
    b=sum(e)%n
    if a!=b:arcs.append((a,b,v))
r=synthesize(roots,tokens,arcs)
state=dict(r.plan.inputs)
for atom in r.atoms:state=apply(atom,state)
assert state==dict(r.plan.outputs)
print(TIP,len(modules),n,len(files),len(arcs),len(tokens),len(r.atoms),r.saved,r.order)
for order in [list(range(n)),list(reversed(range(n)))]:
    print(2*(n+len(arcs))-sum(order.index(u)>order.index(v) for u,v,x in arcs))
