"""One example has identical raw results and different maximal results."""
from historyjoin_path_control import emit,edges
from historyboth_entry_control import short,double,view
from historyjoin_controls import execute


def run(where,build=False):
    a,b,q,r=next(emit(where,[([2,0,1],[0,1],[0,1],[0,2],12,2)]))
    x,y=[view(g+edges(a+b),q) for g in [short,double]]
    assert x==(r,12,2) and y==(r,12,12)
    assert execute(where,"#eval HistorySolver.accept 2 [[0,1]] [[0,1]]")==["true"]
    print("maximal-only separation",x,y)
