"""Validate emitted parent lists and the size bound at widely separated IDs."""
from ast import literal_eval
from emit_controls import execute


pre="""def dumpPacket (p : Packet) := toString (p.rows,p.inputs,p.target)
"""


def parse(line):
    rows,(tips,target)=literal_eval(line)
    assert len(dict(rows))==len(rows)
    return rows,tips,target


def verify(rows,tips,ids):
    old=set(ids)
    for x,parents in rows:
        assert x not in old and set(parents)<=old and 1<=len(parents)<=2
        assert len(set(parents))==len(parents)
        old.add(x)
    assert set(tips)<=old-set(ids)
    assert all(set(tips).isdisjoint(ps) for _,ps in rows)
    assert len(set(tips))==len(tips)


def run(where,build=False):
    ids=[42,3,42]
    cases=[([42,3],7),([3,3,42],3),([42,42],0)]
    src=pre
    for w,n in cases:
        for t in (100,1000000):
            src+=f"#eval IO.println (dumpPacket (render {ids} {t} ⟨{w},42,{n}⟩))\n"
    out=execute(where,src)
    assert len(out)==6
    for i,(w,n) in enumerate(cases):
        sizes=[]
        for j,t in enumerate([100,1000000]):
            rows,tips,c=parse(out[2*i+j])
            verify(rows,tips,ids)
            s=2*n+1+2*len(w)
            assert min(dict(rows))==t and c==42 and len(tips)==2*len(w)
            assert len(rows)<=2*(2*s+2+len(ids))+len(tips)
            sizes.append(len(rows))
        assert sizes[0]==sizes[1]
        print(w,n,sizes)
