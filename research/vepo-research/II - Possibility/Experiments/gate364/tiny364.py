from gate364 import *
from itertools import combinations
for n in (1,2,6):
    L={1:{1},2:{2,3}}
    for i in range(3,n+3):L[i]={i+2}
    R=[(-1,2)]+[(-2,1,i)for i in range(3,n+3)]
    assert units(R,{-1,2},Work())=={-1,2,*range(3,n+3)}
    good=[{i for i in L if mask>>(i-1)&1}for mask in range(1<<len(L))]
    good=[S for S in good if valid(S,R)]
    assert all(len(S)==n+1 for S in good if 1 not in S and 2 in S)
    seq=[set(range(3,j))for j in range(3,n+4)]
    seq+=[seq[-1]|{2}]+[s|{1,2}for s in reversed(seq)]
    assert all(s in good for s in seq)and all(breadth(a^b,L)<=2 for a,b in zip(seq,seq[1:]))
    print('forced',n,len(good),len(seq))
    L[2]={2}
    assert breadth({1,2},L)==2
