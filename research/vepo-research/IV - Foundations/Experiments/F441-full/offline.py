from itertools import permutations,product,combinations
from random import Random
from edit_index import EditIndex,ReadPlan
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def check(m):
    worlds=list(product(permutations(range(m)),repeat=2))
    allmask=(1<<len(worlds))-1
    def code(pred):
        charge(len(worlds))
        return sum(1<<i for i,(p,q) in enumerate(worlds) if pred(p,q))
    bad=[]
    for a,x,y,c in product(range(m),repeat=4):
        if x!=y:
            bad.append(code(lambda p,q:p[x]==a or q[y]==c))
    assert all(f.bit_count()*m*m==(2*m-1)*len(worlds) for f in bad)
    probes=set()
    for t,z,l,r in product(range(3),range(m),range(1<<m),range(1<<m)):
        def pred(p,q):
            b=p.index(z) if t==0 else q.index(z) if t==2 else z
            x,y=((b,q[b]),(p[b],q[b]),(p[b],b))[t]
            return (l>>x)&1 or (r>>y)&1
        cell=code(pred)
        probes.update((cell,allmask^cell))
    probes.discard(0)
    probes.discard(allmask)
    leaves=[]
    ambiguous=0
    for cell in probes:
        charge(len(bad))
        if any(not cell&f for f in bad):
            leaves.append(cell)
            assert cell.bit_count()*m*m<=(m-1)*len(worlds)
            for f,g in combinations(bad,2):
                charge(1)
                if (f&g)&~cell: continue
                ambiguous+=1
                for second in probes:
                    charge(1)
                    assert (second&f&~cell) or (g&~second&~cell)
    print('m probes leaves candidate pairs',m,len(probes),len(leaves),ambiguous)

for m in (2,3): check(m)
rng=Random(441)
for m in range(2,15):
    width=3*m+m%2
    h=width//2
    for trial in range(10):
        charge(2*m*m)
        p,q=[rng.sample(range(m),m) for _ in range(2)]
        a=int(p[1]==0)
        c=int(q[0]==0)
        assert a!=p[1] and c!=q[0]
        left=list(range(m))
        right=list(range(m))
        left[1],left[a]=left[a],left[1]
        right[0],right[c]=right[c],right[0]
        changes=[(left[p[x]],(h+1)*m+x,m+right[q[x]]) for x in range(m)]
        def parity(site):
            i,j=divmod(site,m)
            return (i if i<h else (i-h-j)%h,j)
        assert len({s for g in changes for s in g})==3*m
        assert len({parity(s) for g in changes for s in g})==3*m-2
        for g in changes: assert len(set(map(parity,g)))==3
        for start in range(m):
            index=EditIndex(width)
            active=[]
            for g in changes[start:]:
                charge(2*m+5)
                for s in g:
                    index.transition(s,now_changed=True)
                    active.append(s)
                plan=ReadPlan(index.first_batch())
                assert len(plan.addresses)==3*m-2
                assert index.recover()==tuple(sorted(active))
print('charged incl replay',2*units)
