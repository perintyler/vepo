import json
from collections import Counter,defaultdict
from math import factorial,log2
from pathlib import Path
from random import Random
from edit_index import EditIndex,ReadPlan
from transaction_lanes import split_lanes,rank_lanes
here=Path(__file__).parent
old=here.parent/'F421-revisions'
inputs=json.loads((here/'input.json').read_text())
assert inputs[:-1]==json.loads((old/'input.json').read_text())
rows=json.loads((here/'saved.json').read_text())
assert len(rows)==27
rows+=json.loads((old/'saved.json').read_text())
ids={(i,v,p):(ok,h) for i,v,p,ok,h in rows}
assert len(ids)==87
for i,b,a,ps in inputs:
    for p in ps:
        assert ids[i,b,p]==(False,None)
        assert ids[i,a,p][0] and ids[i,a,p]==ids[i,inputs[-1][2],p]
paths=[p for *_,ps in inputs for p in ps]
assert len(set(paths))==24
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def rank_count(ranks):
    c=[0,0,0]
    ways=1
    for r in ranks:
        if r: ways*=c[r-1]-c[r]
        c[r]+=1
    assert c==[8]*3 and ways>0
    return ways

def mask_count(masks):
    singles=Counter()
    leaves=defaultdict(Counter)
    for x,m in enumerate(masks):
        j=m.bit_length()-1
        lower=m^(1<<j)
        if lower==0: singles[j,x>>(j+1),(x>>j)&1]+=1
        else:
            k=lower.bit_length()-1
            assert lower==1<<k
            leaves[j,k,x>>(k+1)][(x>>k)&1]+=1
    ways=1
    demand=Counter()
    for (j,k,p),c in leaves.items():
        assert c[0]==c[1]
        ways*=factorial(c[0])
        x=p<<(k+1)
        demand[j,x>>(j+1),1-((x>>j)&1)]+=c[0]
    assert demand==singles
    for n in singles.values(): ways*=factorial(n)
    return ways

def deploy(lanes,groups):
    available=[iter([0]+list(range(2,9))),iter(range(135,143)),iter(range(10,18))]
    slots=[next(available[c]) for c in lanes]
    assert len(set(slots))==24
    def outside(s):
        g,j=divmod(s,9)
        return 9*(g if g<14 else (g-14-j)%14)+j
    assert len(set(map(outside,slots)))==24
    for g in groups:
        assert len({slots[x]//9 for x in g})==3
    total=0
    for begin in range(8):
        index=EditIndex(28)
        active=[]
        for g in groups[begin:]:
            charge(200)
            for x in g:
                index.transition(slots[x],now_changed=True)
                active.append(slots[x])
            plan=ReadPlan(index.first_batch())
            assert plan.decode(index.second_batch(plan))==tuple(sorted(active))
            total+=len(plan.addresses)
        for s in reversed(active):
            index.transition(s,now_changed=False)
        assert not index.recover()
    assert total==900

def trial(order,show=False):
    charge(400)
    groups=[tuple(order.index(p) for p in ps) for *_,ps in inputs]
    peers={x:set(g)-{x} for g in groups for x in g}
    masks=[]
    for x in range(24):
        m=0
        for y in peers[x]: m|=1<<((x^y).bit_length()-1)
        masks.append(m)
    def query(active,both):
        assert active==tuple(range(24)) and both
        return tuple(int(min(peers[x])<x)+2*int(max(peers[x])>x) for x in active)
    rank=rank_lanes(24,3,query)
    split=split_lanes(3,tuple(masks))
    if show:
        deploy(rank,groups)
        deploy(split,groups)
    a,b=rank_count(rank),mask_count(masks)
    assert max(a,b)<=factorial(8)**2
    return a,b

limit=factorial(8)**2
total=factorial(24)//(6**8*factorial(8))
print('partitions',total,'upper',limit,'best bits',round(log2(total/limit),5))
for name,order in [('time',paths),('role',sorted(paths,key=lambda p:paths.index(p)%3)),('lex',sorted(paths))]:
    a,b=trial(order,True)
    print(name,a,b,'bits',round(log2(total/a),5),round(log2(total/b),5))
    if name=='role': assert a==b==limit
    if name=='time': assert a==1
rng=Random(435)
orders=[rng.sample(paths,len(paths)) for _ in range(256)]
pairs=[trial(order,i<16) for i,order in enumerate(orders)]
print('random counts at 0 128 255',[(min(v),sorted(v)[128],max(v)) for v in zip(*pairs)])
print('random rank vs mask',sorted(Counter((a>b)-(a<b) for a,b in pairs).items()))
print('charged incl replay',2*units)
