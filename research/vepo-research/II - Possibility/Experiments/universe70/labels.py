from pathlib import Path
import sys,json,hashlib,ast,math
from collections import Counter
base=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(base/'direct54'),str(base/'volume55'),str(base/'obligations11')]
import oracle
from menus import bits,size,price,valid
from source import direct
a,b,t=oracle.snapshots(sys.argv[1])
seen=oracle.audit()
proposals=json.loads(Path('keys.json').read_bytes())
fresh=[]
for n,p,x,h in proposals:
    if (p,x) in seen: assert seen[p,x][:2]==(h,False)
    else: fresh.append([n,p,x,h])
print('previously observed',len(proposals)-len(fresh),'unobserved',len(fresh),Counter(p for n,p,x,h in fresh))
oracle.primary={(p,x) for n,p,x,h in oracle.load('native50/keys.json') if n=='021'}
free,pool=[oracle.menus(a,b,seen,e) for e in (False,True)]
for p in t:
    free.setdefault(p,[b''])
    pool.setdefault(p,[b''])
prior=(base/'certcost57/large.txt').read_text().splitlines()
witness=json.loads(next(line[8:] for line in prior if line.startswith('witness ')))
w=Counter()
dom,boxes=oracle.boxes(a,b,pool,w)
costs={p:[oracle.distances(oracle.rows(x),oracle.rows(t.get(p,b'')),w) for x in xs] for p,xs in pool.items()}
assert set(witness)==set(dom) and all(m and not m&~dom[p] for p,m in witness.items())
assert valid(witness,boxes) and price(witness,costs)==12263 and size(witness)==1011316948992
q=0
for p,m in witness.items():
    for i in bits(m): q+=pool[p][i.bit_length()-1] not in free[p]
assert q==74
tree={p:pool[p][max((costs[p][i.bit_length()-1],i.bit_length()-1) for i in bits(m))[1]] for p,m in witness.items()}
assert direct(a,b)({p:x for p,x in tree.items() if x})
curve=ast.literal_eval(next(s.split('curve ')[1] for s in Path('blind.txt').read_text().splitlines() if s.startswith('work ')))
old=dict(ast.literal_eval(next(s[10:] for s in prior if s.startswith('by charge'))))
print('agreement count',sum(old[i]==v for i,v in enumerate(curve)),len(curve))
print('confirmed optimum',q,size(witness),price(witness,costs),w)
