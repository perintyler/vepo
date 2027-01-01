from itertools import product,permutations
from guards import Leaf,prefixes
from elide import Program
x=Leaf(0o120000,b'x')
y=Leaf(0o100644,b'y')
files=(b'a',b'a/b',b'a/b/sub',b'a/c',b'a/d',b'x')
hosts=[]
for z in product((None,x),repeat=len(files)):
    h={p:q for p,q in zip(files,z) if q}
    if not any(a in h for p in h for a in prefixes(p)):hosts.append(h)

def literal(h,edits):
    tree=h.copy()
    for p,old,new in edits:
        if tree.get(p)!=old:return None
        if not old and any(a in prefixes(p) or p in prefixes(a) for a in tree):return None
        if new:tree[p]=new
        else:del tree[p]
    return tree

checks=passed=reordered=0
options=[{}, {b'a/b':x},{b'a/c':y},{b'a/b':y,b'a/c':x}]
for history in product(options,repeat=3):
    states=[{},*history]
    scripts={}
    for i,(a,b) in enumerate(zip(states,states[1:])):
        scripts[i-1,i]=[(p,a.get(p),b.get(p)) for p in sorted(a.keys()|b.keys()) if a.get(p)!=b.get(p)]
    program=Program(scripts)
    for schedule in permutations(scripts):
        if any(a>b and {p for p,_,_ in scripts[a]}&{p for p,_,_ in scripts[b]}
               for j,b in enumerate(schedule) for a in schedule[:j]):continue
        reordered+=tuple(scripts)!=schedule
        for host in hosts:
            expected=literal(host,[s for e in scripts for s in scripts[e]])
            for amounts in product(*(range(n+1) for n in program.capacity.values())):
                checks+=1
                assert checks<=2000000
                grants=dict(zip(program.capacity,amounts))
                result,work=program.execute(host,(-1,0,1,2),grants,schedule)
                assert result==expected
                passed+=result is not None
print(len(hosts),checks,passed,reordered)
