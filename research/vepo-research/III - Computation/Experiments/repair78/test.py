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
def winner(seq):
    hist=Counter(seq)
    C['votes']+=len(seq)
    q,n=hist.most_common(1)[0]
    return q if n>len(seq)//2 else None
def recover(data):
    dirs=[]
    for bit in range(5):
        d=1<<bit
        col=winner([data[i]^data[i^d] for i in range(32) if not i&d])
        if col is None:return 'tie'
        dirs.append(col)
    shifts=space(dirs)
    if len(set(shifts))!=32:return 'rank'
    b=winner([a^h for a,h in zip(data,shifts,strict=True)])
    if b is None:return 'base'
    patch=[(i,data[i]) for i,q in enumerate(shifts) if data[i]!=b^q]
    if len(patch)>7:return 'budget'
    return dirs,b,patch
def space(dirs):
    h=[0]
    for col in dirs:h+=[x^col for x in h]
    return h
def compile_rows(dirs,b):
    basis={}
    for j,col in enumerate(dirs):
        x=col
        g=1<<j
        for k in sorted(basis,reverse=True):
            if x>>k&1:
                y,t=basis[k]
                x^=y;g^=t
        assert x
        basis[x.bit_length()-1]=(x,g)
    other=[i for i in range(12) if i not in basis]
    assert len(other)==7
    def locate(u):
        g=0
        for k in sorted(basis,reverse=True):
            if u>>k&1:
                y,t=basis[k]
                u^=y;g^=t
                C['pivot']+=1
        return sum(((u>>i)&1)<<j for j,i in enumerate(other)),g
    virtual=[b^x for x in space(dirs)]
    rows=[direct(virtual,u) for u in space([1<<i for i in other])]
    return rows,locate
def test(name,data,expected):
    start=C.copy()
    rec=recover(data)
    if isinstance(rec,str):
        assert rec==expected,(name,rec)
        cols=columns(data)
        for u in range(4096):
            assert direct(data,u)==bitslice(cols,u)
            C['queries']+=2
        print(name,'fallback',rec,dict(C-start))
        return
    dirs,b,patch=rec
    assert len(patch)==expected and all(i in range(32) for i,_ in patch)
    rows,locate=compile_rows(dirs,b)
    setup=C.copy()
    cols=columns(data)
    for u in range(4096):
        word=direct(data,u)
        assert bitslice(cols,u)==word
        i,g=locate(u)
        val=permutation(rows[i],g)
        C['wrong_before']+=int(val!=word)
        for index,actual in patch:
            report=issue(actual^u)==table[-1]
            val=(val&~(1<<index))|(int(report)<<index)
            C['observer']+=1
        assert val==word
        C['queries']+=3
    print(name,dirs,b,len(patch),len(set(rows)),dict(setup-start),dict(C-setup))

rng=random.Random(78261219)
F=space([1,2,4,8,16])
F=[x^2051 for x in F]
def alter(data,indexes,mask):
    return [v^(mask if i in indexes else 0) for i,v in enumerate(data)]
G=alter(F,range(1,32,2),32)
mid=alter(F,range(1,16,2),32)
assert sum(x!=y for x,y in zip(mid,F))==sum(x!=y for x,y in zip(mid,G))==8
unique=alter(F,[0,2,4,8,16,7,10,18],32)
mixed=[0x211,0xd42,0x754,0x328,0xae0]
dense=[x^0x937 for x in space(mixed)]
assert len(set(dense))==32
test('actual',bases,0)
test('broken',alter(bases,[23],32),1)
test('nonzero',F,0)
test('dense',dense,0)
test('duplicate',[dense[1]]+dense[1:],1)
test('seven',alter(dense,[0,2,4,6,8,10,16],1),7)
test('tie',mid,'tie')
test('unique',unique,'tie')
test('deficient',F[:16]*2,'rank')
test('independent',rng.sample(range(4096),32),'tie')
print('total',dict(C))
assert C['observer']<=2000000 and C['votes']+C['queries']<=200000

