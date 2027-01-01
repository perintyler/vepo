from wide263 import *
root=Path(__file__).parent
for label,l in zip('ABC',[l for l in (root/'main.log').read_text().splitlines()if l.startswith('instance ')],strict=True):
    S,B,P=json.loads(l.split(' ',1)[1])
    w=Work()
    _,A=make([list(range(16))]*len(S),B)
    g=Graph(tuple(S),A,True,None,w)
    L,R=sorted(partition(S,A,w),key=lambda Q:score(g,Q,w))
    i,cases,V,H=list(policies(L,R,A,w))[-1]
    assert all(r for _,_,r,_ in cases)
    print(label,[P[j]for j in range(len(S))if not L[j]&R[j]],i,sorted(scope(cases)))
    if i is not None:continue
    c=cases[0][1]
    hist=Counter()
    for side,Q in enumerate([L,R]):
        for j,row in enumerate(c):
            if j not in scope(cases):assert all(z==0 for z in row.values())
    assert str(sorted(scope(cases)))in (root/'main.log').read_text().split('end '+label)[0].split('summary')[-1]
