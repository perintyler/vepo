"""Check parent readiness by scanning emitted rows from left to right."""
from historyreplay_origin_control import get


def valid(ids,rows):
    seen=set(ids)
    for x,ps in rows:
        if x in seen or not set(ps)<=seen:
            return False
        seen.add(x)
    return True


def run(where,build=False):
    row,_=get(where,2,[],[[9,9,3]])
    ids,_,_,rs=row[:4]
    assert valid(ids,rs)
    assert not valid(ids,rs+[rs[0]])
    assert not valid(ids,[(ids[0],[])]+rs)
    assert not valid(ids,[(rs[0][0],[rs[0][0]])]+rs[1:])
    assert not valid(ids,list(reversed(rs)))
    print("schedule accepted, four invalid orders or freshness violations rejected")
