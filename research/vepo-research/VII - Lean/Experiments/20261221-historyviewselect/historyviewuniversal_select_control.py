"""Any pair of distinct tag values permits a singleton selector."""
from historyviewuniversal_tags_control import keys3,trials,product


def run(where,build=False):
    cases=[(k,[1,1,1,1,1],i,j,l) for k in keys3 for i,j in product(range(3),repeat=2)
           if k[i]!=k[j] for l in [[],[2,0],[0,1,2],[1,0,2,1]]]
    assert all(trials(where,cases))
    print(len(cases),"one-slot policies including repeated targets")
