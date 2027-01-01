"""Check a directed family including cycles, hidden rivals and crossings."""
from forkdual_root_control import execute,pre,call,check,member
from forkpool_lower_control import subsets


def run(where,build=False):
    ids=[2,3,4]
    ps=[(x,i) for x in ids for i in [0,1]]+[(2,3),(3,2)]
    gs=list(subsets(ps))
    expected=[member(ids,g,1) for g in gs]
    result=[]
    for j in range(0,len(gs),128):
        src=pre+f"""#eval do
  for g in ({gs[j:j+128]} : List Edges) do
    oneCall {ids} g 5 1 4
"""
        lines=iter(execute(where,src))
        result.extend(check(lines,ids,g,5,1,4)[2] for g in gs[j:j+128])
        assert not list(lines)
    assert result==expected
    print(len(gs),"cases with support for cycles",sum(result),"accepted")
