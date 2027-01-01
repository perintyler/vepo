import itertools,sys
from fractions import Fraction
print(sys.version)
calls=0
for N in range(2,25):
    l=(N-1).bit_length()
    ids=[format(i,'0%db'%l)+'!' for i in range(N)]
    words=[v+''.join(ids) for v in ids]
    # leaf reads exactly binary ID and terminal lookahead
    def tape(i,k):
        global calls
        calls+=1
        assert calls<=500000
        def lex(j):
            v=words[i][j:j+l+1]
            return (j,v,int(v==ids[k]))
        first=lex(0)
        return [first]+([lex((j+1)*(l+1)) for j in range(N)] if first[-1] else [])
    for k in range(N):
        assert len(tape(k,k))==N+1
        assert set(v for _,v,_ in tape(k,k))==set(ids)
        for i in range(N):
            if i!=k:assert tape(i,k)==[(0,ids[i],0)]
    # Any deterministic no-success path is a permutation.
    # By symmetry one such path suffices across all secret identities.
    costs=[]
    for k in range(N):
        known=set();classes=set()
        for i in range(N):
            obs=tape(i,k)
            known.update(v for _,v,_ in obs)
            classes.add(obs[0][-1])
            if len(classes)==2 and len(known)==N:
                costs.append(i+1);break
        assert costs[-1]==max(k+1,2)
    assert max(costs)==N
    assert Fraction(sum(costs),N)==Fraction(N+1,2)+Fraction(1,N)
    print(N,max(costs),Fraction(sum(costs),2*N))
print('calls',calls)
