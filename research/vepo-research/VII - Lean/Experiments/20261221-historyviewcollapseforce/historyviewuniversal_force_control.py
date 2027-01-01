"""A collapsed pair forces the whole pack despite individual feasibility."""
from historyviewuniversal_tags_control import trials,product


def run(where,build=False):
    cases=[(k,[entries,b,1,2,3],0,1,[0,2,3])
           for k in [[0,1,2,3],[0,0,1,2]] for entries,b in product(range(1,4),range(1,7))]
    # Use four defined weights for both maps.
    cases=[(k,c+[2],i,j,l) for k,c,i,j,l in cases]
    rows=trials(where,cases)
    assert all(rows[x] for x in (2,3,4,5)) and sum(rows[18:])==1
    print(len(rows),"individual versus simultaneous entry and byte tests")
