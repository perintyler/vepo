"""One Boolean question can mark at most one member on the positive trace."""
from historybasis_list_control import minimal,indices,implies,N


def run(where,build=False):
    p=(1<<N)-1
    count=0
    for q in range(1<<N):
        if not minimal(q,p):
            continue
        for accept in range(1<<N):
            flag=lambda x: x&accept==x
            changed=[i for i in indices(q) if flag(q)!=flag(q^(1<<i))]
            assert len(changed)<=1
            if changed:
                assert not flag(q) and not implies(q^(1<<changed[0]),p)
            count+=1
    print(count,"singleton-impact checks across all acceptance subsets")
