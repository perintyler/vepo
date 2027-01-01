from joined654 import *
def normalize(chunks,counts,classes):
    desc=defaultdict(list)
    for path,j,r,g,size,_ in chunks:
        if abs(g)!=TRUE:desc[abs(g)].append((path,j,g>0,size))
    def name(i):
        assert desc[i]
        return tuple(sorted(desc[i]))
    def result(z):
        if z is not None:return tuple(sorted((k,tuple(sorted(name(i) for i in S))) for k,S in z))
    active=set(i for b,c,m,tab,r in classes for i in b)
    active.update(i for z in counts for k,S in z for i in S)
    assert len(set(map(name,active)))==len(active)
    full=Counter({result(z):freq for z,freq in counts.items()})
    readout={}
    for b,c,m,tab,r in classes:
        order=sorted(range(len(b)),key=lambda i:name(b[i]))
        assert b
        readout[tuple(name(b[i]) for i in order)]={sum(((j>>i)&1)<<k for k,i in enumerate(order)):result(z) for j,z in enumerate(tab)}
    return full,readout
M={}
for p,V,F,G,D,chunks in data():
    if p[0]!=16:continue
    K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
    counts,classes=combine(V,F,G,D,K,Work())
    M[p[1:]]=normalize(chunks,counts,classes)
for layer in (0,1):
    a,b=M[8,layer]
    c,d=M[0,layer]
    print('compare',layer,len(a),len(c),len(a.keys()&c.keys()),a==c,b==d,len(b.keys()&d.keys()))
    if layer:assert a==c and b==d
    else:assert a.keys()==c.keys() and a!=c and b!=d
for offset in [8,0]:
    a,b=M[offset,0]
    c,d=M[offset,1]
    print('subset',offset,len(a),len(c),len(a.keys()&c.keys()),len(b.keys()&d.keys()))
