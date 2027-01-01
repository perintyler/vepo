"""Exact disjoint subcube discovery. F2 affine test designs with
preimage marking. Seeded randomness here only for deterministic testing."""
from collections import defaultdict,Counter
from itertools import product
import json,random

def token(bits,r,w):
    while r in bits:
        bits.remove(r);r-=1;w['carries']+=1
    assert r>=0
    bits.add(r);w['tokens']+=1

def witness(n,found,w):
    # Only literal incidences contribute to the difference of the two
    # conditional coverages. Equal contributions of free positions cancel.
    w['conditional']+=1
    live=[len(cube) for cube in found]
    at=defaultdict(list)
    for i,cube in enumerate(found):
        for j,b in cube:at[j].append((i,b))
    x=0
    for j in range(n):
        sides=(set(),set())
        for i,b in at[j]:
            w['incidence']+=1
            if live[i]>=0:token(sides[b],live[i],w)
        diff=sides[0]^sides[1]
        bit=int(bool(diff) and min(diff) in sides[0])
        x|=bit<<j
        for i,b in at[j]:
            live[i]=live[i]-1 if b==bit else -1
    return x

def accepts(c,x):
    return all((x>>j)&1==b for j,b in c)

def inverse(rows,j,cube,w):
    # Eliminate by highest bit. Pivots refer only to smaller variables.
    piv={}
    for coord,b in cube:
        row,const=rows[coord];b^=const
        w['equations']+=1
        while row:
            i=row.bit_length()-1
            if i not in piv:
                piv[i]=(row,b);break
            r,v=piv[i];row^=r;b^=v;w['xor']+=1
        if not row and b:return
    free=[i for i in range(j) if i not in piv]
    seq=sorted(piv.items())
    for choice in range(1<<len(free)):
        z=sum(((choice>>k)&1)<<i for k,i in enumerate(free))
        for i,(r,v) in seq:
            z|=(((r&z).bit_count()&1)^v)<<i
        w['back_steps']+=j
        yield z

def image(rows,z):
    return sum((((r&z).bit_count()&1)^c)<<i for i,(r,c) in enumerate(rows))
def discover(n,oracle,seed,kind):
    rng=random.Random(seed);w=Counter()
    mass=set();found={}
    def visit(x):
        literals,label=oracle(x)
        w['calls']+=1
        # Inputs are promised exact. These local checks do not prove
        # disjointness, which is tested separately on the small fixtures.
        assert len(set(a for a,_ in literals))==len(literals)
        assert accepts(literals,x) and literals not in found
        found[literals]=label;w['returned']+=len(literals)
        token(mass,len(literals),w)
        return literals
    j=0
    while mass!={0}:
        if kind=='conditional' or j>n or len(found)**2<1<<j:
            visit(witness(n,found,w))
            continue
        for _ in range(12*(j+1)):
            if mass=={0} or len(found)>1<<j:break
            size=1<<j
            w['planes']+=1;w['points']+=size
            w['max_points']=max(w['max_points'],size)
            rows=[(rng.randrange(size),rng.getrandbits(1)) for _ in range(n)]
            w['randombits']+=n*(j+1)
            marked=bytearray(size)
            def mark(cube):
                w['inversions']+=1
                for z in inverse(rows,j,cube,w):
                    assert not marked[z]
                    marked[z]=1;w['marked']+=1
            for cell in found:mark(cell)
            for z in range(size):
                if marked[z]:continue
                mark(visit(image(rows,z)))
                assert marked[z]
                if mass=={0}:break
        j+=1
    return found,w

def scheduled(n,oracle):
    # Only legal with actual ordered branch literals from a decision tree.
    stack=[()];found={};w=Counter()
    while stack:
        prefix=stack.pop()
        x=sum(b<<j for j,b in prefix)
        path,label=oracle(x)
        assert path[:len(prefix)]==prefix and path not in found
        found[path]=label
        w['calls']+=1;w['returned']+=len(path)
        for k in range(len(prefix),len(path)):
            j,b=path[k];assert b==0
            # The executable tiny oracle copies prefixes, the linear
            # construction stores parent pointers at a persistent node.
            stack.append(path[:k]+((j,1),));w['copied']+=k+1
    return found,w

def greedy(n,oracle):
    # Numeric sweep skipping known labels by memoized mask tests.
    w=Counter();found={};mass=set()
    for x in range(1<<n):
        w['vectors']+=1
        def covered():
            for c in found:
                w['masks']+=1
                if accepts(c,x):return True
            return False
        if not covered():
            p,l=oracle(x);w['calls']+=1;found[p]=l
            token(mass,len(p),w)
            if mass=={0}:break
    return found,w

def parse(pattern):
    return tuple((i,int(bit)) for i,bit in enumerate(pattern) if bit!='*')
def oracle_for(parts):
    return lambda x:next((p,l) for p,l in parts.items() if accepts(p,x))
def random_tree(rng,n,maxdepth,perfect=False):
    leaves={}
    def rec(path,unused):
        if not unused or len(path)==maxdepth or (not perfect and rng.randrange(5)==0):
            leaves[path]=rng.randrange(4);return
        j=rng.choice(unused)
        for b in (0,1):rec(path+((j,b),),[i for i in unused if i!=j])
    rec((),list(range(n)))
    return leaves
def crossed(q):
    parts=['000','111','*01','1*0','01*']
    return {parse(''.join(t)):i%3 for i,t in enumerate(product(parts,repeat=q))}
def chain(n):
    return {tuple([(z,0) for z in range(i)]+([(i,1)] if i<n else [])):i for i in range(n+1)}
def selector(d):
    m=1<<d
    return {tuple([(m+i,(j>>i)&1) for i in range(d)]+[(j,b)]):b for j in range(m) for b in [0,1]}

def run():
    seed=241219;rng=random.Random(seed);tiny=Counter()
    def test(n,parts,ordered,tag=None):
        k=len(parts)
        assert sum(1<<(n-len(p)) for p in parts)==1<<n
        # Deterministic ground truth outside the scheduling counters.
        for i,p in enumerate(parts):
            for q in list(parts)[:i]:
                assert any(dict(q).get(j)==1-b for j,b in p)
        oracle=oracle_for(parts)
        def scrambled(x):
            p,l=oracle(x)
            return tuple(sorted(p)),l
        truth={tuple(sorted(p)):l for p,l in parts.items()}
        stats={}
        for mode in ['conditional','hybrid']:
            answer,w=discover(n,scrambled,seed+k*37+n,mode)
            assert answer==truth and w['calls']==k
            stats[mode]=dict(w)
        if ordered:
            answer,w=scheduled(n,oracle)
            assert answer==parts and w['calls']==k
            stats['ordered']=dict(w)
        if n<=12:
            answer,w=greedy(n,scrambled)
            assert answer==truth
            stats['numeric']=dict(w)
            if not tag:
                for x in range(1<<n):
                    p,l=scrambled(x);assert truth[p]==l
                    tiny['vectors']+=1
        if tag:print(json.dumps([tag,n,k,max(map(len,parts)),stats]))
        else:
            tiny['instances']+=1;tiny['cells']+=k
            for key,val in stats['hybrid'].items():tiny[key]+=val
    for _ in range(400):
        n=rng.randrange(1,8)
        test(n,random_tree(rng,n,rng.randrange(1,n+1)),True)
    for _ in range(250):
        n=rng.randrange(3,8)
        perm=rng.sample(range(n),3);bits=rng.randrange(8)
        cells={tuple((perm[j],b^((bits>>j)&1)) for j,b in p):l for p,l in crossed(1).items()}
        test(n,cells,False)
    # A repeated query to any already fixed bit is determined. Remove
    # repeats in order, verify actual paths including the repeats by replay.
    for _ in range(100):
        n=rng.randrange(1,8);parts=random_tree(rng,n,n)
        oracle=oracle_for(parts)
        for x in range(1<<n):
            p,_=oracle(x);long=tuple(a for a in p for _ in range(2))
            assert accepts(long,x) and tuple(dict.fromkeys(long))==p
        test(n,parts,True)
    for _ in range(200):
        n=rng.randrange(1,9);j=rng.randrange(7)
        rows=[(rng.randrange(1<<j),rng.randrange(2)) for _ in range(n)]
        cube=tuple((i,rng.randrange(2)) for i in range(n) if rng.randrange(2))
        exact=[z for z in range(1<<j) if accepts(cube,image(rows,z))]
        assert sorted(inverse(rows,j,cube,Counter()))==exact
    print(json.dumps(['tiny',tiny]))
    for d in [4,6,8]:test(d+3,random_tree(rng,d+3,d,True),True,'full')
    for d in [5,7]:test((1<<d)+d,selector(d),True,'selector')
    for q in [2,3]:test(3*q,crossed(q),False,'crossed')
    for n in [12,80]:test(n,chain(n),True,'chain')
    # Failure control for a canonical-minimum neighbor walk.
    parts=crossed(1);todo=[0];seen=set()
    while todo:
        c,_=oracle_for(parts)(todo.pop())
        if c in seen:continue
        seen.add(c)
        center=sum(b<<j for j,b in c)
        todo.extend(center^(1<<j) for j,b in c if b==0)
    assert set(parts)-seen=={parse('111')}
    masks=[parse('0*'),parse('*0')]
    assert sum(1<<(2-len(c)) for c in masks)==4
    assert [x for x in range(4) if not any(accepts(c,x) for c in masks)]==[3]
    print('missed 111, overlap misses 11')
if __name__=='__main__':run()

