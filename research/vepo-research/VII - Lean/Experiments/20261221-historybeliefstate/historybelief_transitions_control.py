"""Every new mandatory key was offered by the current event."""
from historybelief_union_control import unions,language
from historypreview_compare_control import tree


def run(where,build=False):
    ts=language((2,2,(1,2,1)),(1,0,0),5)
    total=0
    for d in range(7):
        data=unions(ts,d)
        roots,out=tree(ts,d)
        assert all(not data[r] for r in roots)
        for a,children in out.items():
            for b in children:
                k,h=b[0][-1]
                assert not h or k in data[a]
                assert data[b]<=data[a]|{k}
                total+=1
    print(total,"uniform state transitions across aliased completions")
