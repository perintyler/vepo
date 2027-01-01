"""At one-event preview with no errors, any obligations name one Boolean key."""
from historybelief_union_control import unions,language,game


def run(where,build=False):
    cap=(1,0,(0,0))
    ts=language(cap,(0,1),7,False)
    for (past,view),must in unions(ts,1).items():
        if not view:
            assert not must
        else:
            (x,b),=view
            assert must<={x if b else 1-x}
    assert game(ts,1,cap) and not game(ts,0,cap)
    print(len(ts),"error-free traces, one-event forecast sufficient")
