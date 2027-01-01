from modules202 import *
from edit_routes import distribution,Work
def verify(n,m,ring):
    adj,U=spec(n,m,ring)
    assert len(adj)<=1024
    old,new=files(adj)
    fam=compile_family(old,new,whole_files=True)
    edges={(i,j) for i,e in adj.items() for j in e}
    assert fam.exemptions==0 and set(fam.clauses)=={(-i-1,j+1) for i,j in edges}
    deg=Counter(v for e in edges for v in e)
    bags=width(n,m,U)
    for v in adj:
        pos=[k for k,b in enumerate(bags) if v in b]
        assert len(pos)==max(pos)-min(pos)+1
    assert all(any(i in b and j in b for b in bags) for i,j in edges)
    # Each group contains a directed spanning cycle or is a singleton.
    owner={j:i for i,row in enumerate(U)for j in row}
    for row in U:
        if len(row)>1:assert all((i,j) in edges for i,j in zip(row,row[1:]+row[:1]))
    links={(owner[i],owner[j])for i,j in edges if owner[i]!=owner[j]}
    assert all(i>j for i,j in links)
    small,_=spec(n,m,False)
    assert links=={(i,j)for i,e in small.items() for j in e}
    print(n,m,ring,len(adj),len(edges),max(deg.values()),max(map(len,bags))-1,len(U),sha256(b''.join(new.values())).hexdigest())
    try:
        g=Groups.compile(old,new)
        assert g.units==[sum(1<<j for j in r) for r in U]
    except OverflowError as e:
        assert len(adj)>256
        print("expected",e)
        return
    if n==225 and not ring:
        w=Work()
        try:
            hist,cut=distribution(g.pred,w)
            assert hist[0]==2**n+2**m+1
            print('dist',cut,hist[0],max(hist),w)
        except OverflowError as e:print('cap',e,w)
for n in (6,77,225):
    for mode in (False,True):verify(n,2,mode)
