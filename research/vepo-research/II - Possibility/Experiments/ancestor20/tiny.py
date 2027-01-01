from finish import *
import io
from itertools import permutations
rng=random.Random(429)
def graphs():
    for n in (1,2,3):
        edges=list(permutations(range(1,n+1),2))
        for m in range(1<<len(edges)):
            yield n,tuple(sorted((-x,y) for j,(x,y) in enumerate(edges) if m>>j&1))
    for n in range(4,8):
        for _ in range(24):
            yield n,tuple(sorted((-x,y) for x,y in permutations(range(1,n+1),2) if rng.randrange(5)==0))

def valid(n,f):
    return [m for m in range(1<<n) if all(not m>>(-x-1)&1 or m>>(y-1)&1 for x,y in f)]

table=[]
expected=[]
cnt=0
tests=0
work=0
for n,f in graphs():
    cnt+=1
    m,root,reach,free=setup(n,f)
    b=Packed(m)
    out=b.derive(root,reach,free,'cone')
    assert b.derive(root,reach,free,'single')==out
    feasible=valid(n,f)
    opt=[]
    for p in range(1<<n):
        winner=min(feasible,key=lambda x:((x^p).bit_count(),x))
        assert b.winner(out,p)==winner
        opt.append(winner)
        tests+=1
        work+=len(feasible)
    for s in range(n):
        for p in range(1<<n):
            assert not opt[p]&~opt[p|(1<<s)]
    own={i:b.mass[v] for i,v in out.items()}
    tasks=plan(reach,free)
    jobs=sorted(set(tasks.values()))
    results={}
    def rename(x): return x+offset if x>=2 else x
    offset=len(table)
    for k in range(2,len(b.raw)):
        lev,l,r=b[k]
        table.append((lev,rename(l),rename(r)))
    for i,j in jobs:
        v=b.join('both',out[i],out[j])
        results[i,j]=v>>len(free)
        expected.append((rename(out[i]),rename(out[j]),v<<(7-n)))
    pairs=matrix(reach,free,own,{},results)
    for (i,j),value in pairs.items():
        assert value==sum(bool(x>>(i-1)&1) and not x>>(j-1)&1 for x in opt)
        assert b.mass[b.join('diff',out[i],out[j])]==value
print('graphs',cnt,'preferences',tests,'mask comparisons',work,'nodes',len(table))
raw=[(7,2+len(table))]+table+[(x,y) for x,y,_ in expected]
q=run([sys.argv[1]],input=''.join(' '.join(map(str,row))+'\n' for row in raw),capture_output=True,check=True,text=True)
assert [tuple(map(int,line.split())) for line in q.stdout.splitlines()]==expected
print('native',len(expected),q.stderr.strip())
