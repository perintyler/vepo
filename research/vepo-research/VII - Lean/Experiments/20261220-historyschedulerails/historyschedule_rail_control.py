"""Reconstruct the two predecessor chains and test prefix truncation."""
from historyschedule_order_control import valid,get


def run(where,build=False):
    row,v=get(where,2,[],[[2,2,3]])
    ids,_,_,rs=row[:4]
    h=2*len(v)+3
    rail=rs[:h]
    root=rail[0][0]
    assert rail==[(root,[])]+[(x,[max(root,x-2)]) for x in range(root+1,root+h)]
    assert valid(ids,rail)
    assert not valid(ids,rail[::-1]) and not valid(ids,rail[1:])
    for i in range(h-2):
        assert not valid(ids,rail[:i]+rail[i+1:])
    print(h,"competitor rows, each parent omission rejected")
