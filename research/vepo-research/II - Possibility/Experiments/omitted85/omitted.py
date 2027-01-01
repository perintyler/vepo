from check import *
from relation import reverse
from itertools import product
data=load(Path(sys.argv[1]))
names,rows=extract(data,10000)
var=[i for i,x in enumerate(data[1]) if x>1]
loR,hiR=reverse(rows,Counter())
gate={names.index(n.encode()) for n in ['layer_attr','qa_queue_strict_partial_accept_and_clean_batch','qa_queue_strict_partial_accept_and_clean_land']}
possible=Counter()
outside={}
def value(mask):
    tags=defaultdict(list)
    for n in bits(mask):
        for p,c in rows[n].items():
            if p not in var:continue
            part=defaultdict(int)
            for j,(b,_) in enumerate(c):part[b]|=1<<j
            tags[p].extend(part.values())
    return tuple(split(data[1][p],tags[p]) for p in var)
@lru_cache(None)
def projection(mask):return value(mask)
changes=sum(n for n,parts in rows.items() if any(len(set(v))>1 for v in parts.values()))
for j in range(len(names)):
    if j in gate:continue
    mask=1<<j
    a,b=[projection(sum(n for n in bits(changes) if d[n]&mask)) for d in (loR,hiR)]
    if finer(a,P):
        assert a==b
        possible[a]+=1
    else:
        assert a==b
        if size(a)>1:outside[j]=a
assert sum(possible.values())==2334 and possible[P]==2267
assert len(outside)==5 and len(names)-2334-3-5==489
axes={}
for j,part in outside.items():
    i,=[i for i,c in enumerate(part) if len(c)>1]
    assert len(part[i])==2 and i not in axes
    axes[i]=part[i]
    print(names[j],i,part[i])
assert set(axes)=={9,11,12,14,15} and axes[14]==P[14]
assert all(dominates(P[i],c) for i,c in axes.items() if i!=9)
assert P[3]==(127,) and P[9]==(15,)
assert all(len(P[i])>=2 for i in (11,12,14,15))
def make(z):
    r=[0]*len(data[1])
    for i,col in axes.items():
        r[var[i]]=next(bits(col[z])).bit_length()-1
    r[var[3]]=5*z
    return tuple(r)
def lost(a,b):
    bad=0
    for n,t in rows.items():
        for p,v in t.items():
            if v[a[p]][0]!=v[b[p]][0]:
                bad|=n
                break
    while True:
        new=bad
        for n,t in rows.items():
            if not n&bad and any(v[a[p]][1]&bad for p,v in t.items()):new|=n
        if bad==new:return bad
        bad=new
a,b=map(make,[0,1])
assert lost(a,b).bit_count()==2342
print('opposite distance',lost(b,a).bit_count())
m=0
for x in product(range(2),repeat=6):
    v=list(a)
    for bit,i in zip(x,axes):v[var[i]]=next(bits(axes[i][bit])).bit_length()-1
    v[var[3]]=5*x[-1]
    m=max(m,(lost(v,a)&lost(v,b)).bit_count())
assert m<=2336
print('64 query maximum',m)
print('curve',size(P),size(P)//2+1,[2]*6)
