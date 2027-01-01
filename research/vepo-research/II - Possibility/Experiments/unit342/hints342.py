from splice341 import *
_,_,_,V,C,L=data()
U=max(regions(V,C,Work()),key=len)
w=Work();sets=[]
with Solver()as s:
    s.add(encode(V,C,L,U,9))
    for j in range(8):
        assert s.check()=='sat'
        X,Y=s.values(V,U)
        for T in cuts(X,Y,C,w):
            sets.append(sorted(T))
            s.add('\n'.join(hybrid(C,T,U,w)))
    assert len(sets)==53
    print(s.used,s.size,Counter(files(t,L)for t in sets))
    print(json.dumps(sets,separators=(',',':')))
