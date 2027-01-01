from collections import Counter
import itertools,json,random
from pathlib import Path
C=Counter()
ALL=(1<<32)-1
LO=[sum(1<<j for j in range(32) if not j>>i&1) for i in range(5)]
root=Path(__file__).parent.parent/'forks75'
setup=json.loads((root/'payload1.setup').read_text())
ledger=json.loads((root/'payload1.ledger').read_text())
table=setup['table']
def issue(w):return table[2*(w&63).bit_count()+(w>>6).bit_count()]
a,b,c=b'package p\nfunc f( func x 1 for func /*',b'\n*/ {/*',b'\n*/ int .) {}\n\nfunc g() {}\n'
model=a+b'@'*6+b+b'@'*6+c
def initial(e):
    r=next(x['response']['result']['structuredContent'] for x in ledger[1:] if x['request']['params']['arguments']['delta']==e['pin'])
    assert r['delta_id']==e['pin'] and r['digest']==e['after']
    data=r['content'].encode()
    assert all((x in (10,32) if y==64 else x==y) for x,y in zip(data,model,strict=True))
    bits=[int(x==10) for x,y in zip(data,model) if y==64]
    assert 2*sum(bits[:6])+sum(bits[6:])==e['state']
    return sum(x<<j for j,x in enumerate(bits))
bases=list(map(initial,setup['edges']))
assert len(set(bases))==32
rng=random.Random(76261219)
def balls(r):
    return [sum(1<<y for y in range(32) if (x^y).bit_count()<=r) for x in range(32)]
def mincover(r):
    B=balls(r)
    volume=B[0].bit_count()
    def extend(used,remaining,left):
        C['nodes']+=1
        assert C['nodes']<=500000
        if not remaining:return used
        if remaining.bit_count()>left*volume:return
        pivot=(remaining&-remaining).bit_length()-1
        options=[j for j in range(32) if B[pivot]>>j&1]
        for j in sorted(options,key=lambda j:-(B[j]&remaining).bit_count()):
            res=extend(used+[j],remaining&~B[j],left-1)
            if res:return res
    for n in range((32+volume-1)//volume,33):
        centers=extend([0],ALL^B[0],n-1)
        if centers:return centers
def permutation(w,code):
    for i in range(5):
        if code>>i&1:
            gap=1<<i
            v=(w^(w>>gap))&LO[i]
            w=w^v^(v<<gap)
            C['swaps']+=1
    return w
def bitslice(columns,update,outside=None):
    lanes=[[],[],[],[],[]]
    for i,col in enumerate(columns):
        if col is None:continue
        lanes[int(i<6)].append(col^(ALL if update>>i&1 else 0))
        C['plane_xor']+=1
    if outside is not None:
        for i in range(3):lanes[i].append(ALL if outside>>i&1 else 0)
    for i,group in enumerate(lanes):
        while len(group)>=2:
            x,y=group.pop(),group.pop()
            t=x^y
            carry=x&y
            C['add_ops']+=2
            if group:
                z=group.pop()
                carry|=t&z
                t^=z
                C['add_ops']+=3
            group.append(t)
            lanes[i+1].append(carry)
    a,b,c,d,e=[v[0] if v else 0 for v in lanes]
    C['threshold_ops']+=4
    return e|d|(c&(a|b))
def direct(data,u):
    C['observer']+=len(data)
    return sum(int(issue(v^u)==table[-1])<<j for j,v in enumerate(data))
def columns(data):
    return [sum(((v>>i)&1)<<j for j,v in enumerate(data)) for i in range(12)]
assert all((v==table[-1])==(i>=5) for i,v in enumerate(table)) and len(set(table))==2
sites=[(bases[1<<i]^bases[0]).bit_length()-1 for i in range(5)]
def inside(g):return sum(1<<pos for i,pos in enumerate(sites) if g>>i&1)
assert len(set(sites))==5 and all(bases[j]==bases[0]^inside(j) for j in range(32))
mask=inside(31)
def indexes(u):
    g=sum(((u>>pos)&1)<<i for i,pos in enumerate(sites))
    b=(u^bases[0])&~mask
    z=2*(b&63).bit_count()+(b>>6).bit_count()
    return z,g
outside={indexes(u)[0] for u in range(4096)}
inside_score=[2*(v&mask&63).bit_count()+((v&mask)>>6).bit_count() for v in bases]
def canon(z):return sum(int(s+z>=5)<<j for j,s in enumerate(inside_score))
rows=[canon(z) for z in range(6)]
orbits=[{permutation(row,t) for t in range(32)} for row in rows]
assert sum(map(len,orbits))==len(set.union(*orbits))
assert all(len(o)==32 for o in orbits[:-1]) and len(orbits[-1])==1
print('sites',sites,'outside',sorted(outside),'cuts',rows,'sizes',list(map(len,orbits)))
print('cover')
tables=[]
for r in range(6):
    centers=mincover(r)
    route={g:min(range(len(centers)),key=lambda i:(g^centers[i]).bit_count()) for g in range(32)}
    stored=[[permutation(row,c) for c in centers] for row in rows[:-1]]
    tablebits=32*(len(stored)*len(centers)+1)
    routing=0 if r in (0,5) else 5*len(centers)+(len(centers)-1).bit_length()*32
    print(r,len(centers),centers,tablebits,routing,C['nodes'])
    assert all((g^centers[j]).bit_count()<=r for g,j in route.items())
    tables.append((route,centers,stored))
allcols=columns(bases)
vary=[x if (mask>>i&1) else None for i,x in enumerate(allcols)]
dense=[direct(bases,u) for u in range(4096)]
scalar=[issue(v)==table[-1] for v in range(4096)]
C['observer']+=len(scalar)
two=[[permutation(canon(z),g) for g in range(32)] for z in sorted(outside)]
alter=bases.copy()
alter[23]^=1<<5
other=columns(alter)
print('setup',dict(C))
setup=C.copy()
for u,w in enumerate(dense):
    z,g=indexes(u)
    k=min(z,5)
    assert w==sum(scalar[b^u]<<j for j,b in enumerate(bases))==two[z][g]
    before=C.copy()
    assert bitslice(allcols,u)==w
    if not u:print('full bitslice',dict(C-before))
    before=C.copy()
    assert bitslice(vary,u,k)==w
    if not u:print('specialized',dict(C-before))
    for r,(route,centers,stored) in enumerate(tables):
        if k==5:result=ALL
        else:
            j=route[g]
            steps=g^centers[j]
            result=permutation(stored[k][j],steps)
            C['stage'+str(r)]+=steps.bit_count()
        assert w==result
    expected=direct(alter,u)
    assert bitslice(other,u)==expected
    C['invalid_cube']+=int(expected!=w)
    C['queries']+=12
assert C['observer']<=1000000 and C['queries']<=1000000
assert C['invalid_cube']>0
print('query',dict(C-setup))
print('distinct',len(set(dense)))

