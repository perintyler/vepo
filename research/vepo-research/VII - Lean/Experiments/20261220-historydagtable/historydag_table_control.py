"""Check that auxiliary chain labels do not compete across distinct inputs."""
from itertools import combinations_with_replacement
from historydag_cut_control import emit,answer,distances
from historycaps_lift_control import winner


def run(where,build=False):
    words=[[0,1,1],[2,0,1,0],[3,3,3,1,2],[1,4,0,2]]
    count=0
    for w,(hi,lo,s,c,b,l) in zip(words,emit(where,[(v,v[0]) for v in words]),strict=True):
        for g in [hi,lo]:
            old={x:{} for x in w}
            for x in old:
                d=distances(g,x)
                old[x][x]=0
                if g==hi or x!=w[0]:
                    old[x][c]=len(w)+1
                for i in old:
                    delta=len(w)*int(i==x)-w.count(i)
                    for sign in [-1,1]:
                        old[x][c+1+2*i+int(sign==1)]=len(w)+1+sign*delta
                expected=old[x]|{x+j*b:j for j in range(1,l+1)}
                assert d==expected
            for k in range(2,6):
                for v in combinations_with_replacement(sorted(old),k):
                    assert answer(g,v)==winner(old,v)
                    count+=1
    print(count,"winners including own-source words and hidden slots")
