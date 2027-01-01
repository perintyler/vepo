"""All parent-first unary forests with at most four fresh labels and all maximal subsets."""
from itertools import combinations,product
from historysharp_entry_control import project
from historyboth_entry_control import view


def run(where,build=False):
    tested=hits=0
    for d in range(5):
        fresh=list(range(5,5+d))
        for ps in product(*[[None,0,1]+fresh[:i] for i in range(d)]):
            edges=[(i,j) for i,j in zip(fresh,ps) if j is not None]
            for n in range(3,d+3):
                for labels in combinations([0,1]+fresh,n):
                    top=view([(0,1)]+edges,labels)[0]
                    dest=list(project(edges,top))
                    tested+=1
                    if len(dest)==n and dest.count(1)==1:
                        assert set(top)<=set(fresh)
                        hits+=1
    assert hits
    print(tested,"combinations,",hits,"full retained splits, all fresh")
