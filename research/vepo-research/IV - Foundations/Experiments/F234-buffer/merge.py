from itertools import combinations_with_replacement
from math import comb
ops=0
for D in range(2,10):
    n=D-1
    cells=[(i,j) for i in range(n) for j in range(1,D)]
    codes=set()
    peak=0
    for g in combinations_with_replacement(range(1,D+1),n):
        assert ops+1<=150000
        ops+=1
        signature=sum(1<<z for z,(i,j) in enumerate(cells) if g[i]<=j)
        assert signature not in codes
        codes.add(signature)
        index=0
        j=1
        path=[]
        answers=[]
        while index<n and j<D:
            path.append((index+1,j))
            if g[index]<=j:
                answers.append(j)
                index+=1
            else:j+=1
        answers.extend([D]*(n-index))
        assert tuple(answers)==g
        peak=max(peak,len(path))
    assert len(codes)==comb(2*n,n) and peak==2*n-1
    assert all(any(v^(1<<z) in codes for v in codes) for z in range(len(cells)))
    assert max(sum((v^(1<<z)) in codes for z in range(len(cells))) for v in codes)==2*n-1
    print(D,len(codes),peak,n*n,ops)
