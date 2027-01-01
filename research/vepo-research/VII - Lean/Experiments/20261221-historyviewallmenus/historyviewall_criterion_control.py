"""Test the all-menu formulas independently of the identifying-menu requirement."""
from historyviewall_controls import execute
from historyviewmenus_catalog_control import partitions,product,subsets,adequate,literal_eval,model,table


def sample(where,n,rev,joint):
    code=f"""#eval do
  for m in [:{2**(2**n)}] do
    IO.println (packedSample {n} {str(rev).lower()} {str(joint).lower()} m)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==2**(2**n)
    return rows


def compare(where,rev,joint,graphs=None,order=None):
    if graphs is None:
        graphs,order=[model(2,i) for i in range(4)],list(range(6))
    menus=partitions(graphs,order,joint)
    ident=tuple(range(4))
    rows=sample(where,2,rev,joint)
    for m,chosen in enumerate(rows):
        assert len(set(chosen))==len(chosen)
        for xs in subsets(4):
            accept=all(adequate(xs,ident,p,m) if rev else adequate(xs,p,ident,m) for p in menus)
            assert accept==(set(chosen)<=set(xs)),(rev,joint,m,chosen,xs)
    print("All menus",rev,joint,len(menus),"partitions, 256 decisions")
    return rows


def run(where,build=False):
    for rev,joint in product([False,True],repeat=2):
        assert sample(where,0,rev,joint)==[[],[0]]
        assert sample(where,1,rev,joint)==([[],[0],[1],[0,1]] if rev else
                                           [[],[0,1],[0,1],[0,1]])
    print("24 small-width selectors")
