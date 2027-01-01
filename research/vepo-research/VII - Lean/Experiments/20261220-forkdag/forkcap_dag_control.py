"""Compare the DAG cap with local exclusion of a return from i."""
from forkcap_cap_control import graphs, length
from forkcap_controls import execute
from range_sheet_control import distances


def acyclic(g):
    return all(x not in distances(g,y) for x,y in g)


def run(where,build=False):
    for ids,i,cap in [([1,2],0,3),([0,1],2,2)]:
        local=[(length(g,ids,i),g) for g in graphs()
               if not any(y in distances(g,i) for y in ids)]
        dag=[(length(g,ids,i),g) for g in graphs() if acyclic(g)]
        assert len(dag)==543
        assert any(not acyclic(g) for _,g in local)
        assert max(k or 0 for k,g in dag)==max(k or 0 for k,g in local)==cap
        print(ids,i,len(dag),"DAGs,",len(local),"local exclusion, cap",cap)
    src="""#eval do
  for extra in [[(3,3)],[(0,3),(3,2)]] do
    IO.println (first [1,2] ([(1,0),(2,0)]++extra) 4 0)
"""
    assert execute(where,src)==["none","(some 4)"]
