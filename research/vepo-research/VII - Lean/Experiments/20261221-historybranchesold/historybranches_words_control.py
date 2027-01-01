"""Test repeated words. Reverse the ID tie as a falsifying control."""
from historybranches_structure_control import families,answer,product,branches


def run(where,build=False):
    count=0
    for n,bits,g in families(4):
        base=branches(n,[])
        for length in range(2,5):
            for w in product(range(n+2),repeat=length):
                assert answer(base,w)[1]==answer(g,w)[1]
                count+=1
    swap=lambda x:1-x if x<=1 else x
    rows=[[(swap(i),swap(j)) for i,j in branches(2,[b,b])] for b in (False,True)]
    assert [answer(g,[2,3])[1] for g in rows]==[1,0]
    print(count,"old words plus a reversed tie flip")
