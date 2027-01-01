from contexts import *
from line_edits import _HEAD
import random,itertools
d=Path(sys.argv[1])
files,dup=inputs(d)
assert not dup
keys=json.loads((d/'keys.json').read_bytes())
anchors={p:0 for p in files}
length=Counter()
for i,(_,p,x,h) in enumerate(keys):
    if len(files[p])>1:
        raw=(d/str(i)).read_bytes()
        length['source']+=len(raw)
        length['heads']+=len(list(_HEAD.finditer(raw)))
for p,variants in files.items():
    if len(variants)==1:continue
    for name in set.union(*(set(v) for v in variants)):
        values=[v.get(name) for v in variants]
        length['spans']+=1
        length['changed']+=len(set(values))>1
        length['changed_fn']+=len(set(values))>1 and any(t and t[0] for t in values)
        length['covered']+=sum(len(t[1]) for t in values if t)
        length['covered_fn']+=sum(len(t[1]) for t in values if t and t[0])
        length['functions']+=sum(bool(t and t[0]) for t in values)
print(length)
rng=random.Random(7601)
for broad in (False,True):
    links=observe(files,dup,broad)
    names,ds,boxes,ans=json.loads((d/f'{int(broad)}items.json').read_bytes())
    counts=Counter()
    wit=set()
    def get(path,slot,name,provider=False):
        f=files[path][slot].get(name)
        return f[1] if f and (not provider or f[0]) else None
    for line,active in links.items():
        p,u,q,v=line
        a=get(p,0,u)
        b=get(q,0,v,True)
        for i in active:wit.add((line,get(p,i,u),b))
        if 0 in active:
            for j in range(len(files[q])):wit.add((line,a,get(q,j,v,True)))
        if p in names and q in names:
            ch=any(get(p,i,u)!=a for i in active)
            pr=any(get(q,j,v,True)!=b for j in range(len(files[q])))
            counts[ch,pr]+=1
    print('varies',counts,'witness',len(wit))
    for kind in ('items','files'):
        _,_,_,(n,m,product)=json.loads((d/f'{int(broad)}{kind}.json').read_bytes())
        mix=[list(bits(x)) for x in product]
        assert math.prod(map(len,mix))==m
        for fun in (min,max,rng.choice):
            z=anchors|{p:fun(row).bit_length()-1 for p,row in zip(names,mix)}
            for (p,u,q,v),active in links.items():
                if z[p] in active:
                    assert ((p,u,q,v),get(p,z[p],u),get(q,z[q],v,True)) in wit
                if kind=='files':assert not(z[p] and z[q])
tests=0
for _ in range(100):
    n=rng.randint(2,4)
    ds=tuple((1<<rng.randint(2,4))-1 for i in range(n))
    constraints=[]
    for i,j in itertools.combinations(range(n),2):
        if rng.randrange(2):
            constraints.append(((i,rng.randint(1,ds[i]>>1)<<1),(j,rng.randint(1,ds[j]>>1)<<1)))
    count,m,ans=solve(ds,constraints,Counter())
    best=total=0
    for product in itertools.product(*(range(1,x+1) for x in ds)):
        tests+=1
        assert tests<=3000000
        if any(all(product[i]&s for i,s in edge) for edge in constraints):continue
        k=math.prod(x.bit_count() for x in product)
        best=max(best,k)
        total+=k==1
    assert (count,m)==(total,best)
print('tiny',tests)
